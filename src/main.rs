use std::{
    env, fs,
    io::{self, Write},
    process::{Command, ExitCode},
};

fn parse_url(input: &str) -> Option<(&'static str, String)> {
    let path = input.trim().split(['?', '#']).next()?;
    let mut parts = path
        .strip_prefix("https://")?
        .trim_end_matches('/')
        .split('/');
    if !matches!(
        parts.next()?,
        "instagram.com" | "www.instagram.com" | "m.instagram.com"
    ) {
        return None;
    }
    let kind = match parts.next()? {
        "reel" | "reels" => "reel",
        "p" => "p",
        _ => return None,
    };
    let id = parts.next()?;
    if parts.next().is_some()
        || id.is_empty()
        || !id
            .bytes()
            .all(|c| c.is_ascii_alphanumeric() || matches!(c, b'-' | b'_'))
    {
        return None;
    }
    Some((kind, format!("https://www.instagram.com/{kind}/{id}/")))
}

fn download(url: &str) -> Result<(), String> {
    let folder = env::current_exe()
        .map_err(|e| e.to_string())?
        .with_file_name("Reels");
    println!("Carpeta de destino: {}", folder.display());
    let bundled = folder.with_file_name("runtime").join("python.exe");
    let folder = env::var_os("REELDROP_DATA")
        .map(|d| std::path::PathBuf::from(d).join("Reels"))
        .unwrap_or(folder);
    let python = if bundled.is_file() {
        bundled
    } else {
        "python".into()
    };
    let status = Command::new(python)
        .args([
            "-m",
            "yt_dlp",
            "--ignore-config",
            "--no-playlist",
            "--no-overwrites",
            "-f",
            "best[ext=mp4]/best",
            "-P",
        ])
        .arg(folder)
        .args(["-o", "%(id)s.%(ext)s", "--", url])
        .status()
        .map_err(|e| format!("No se pudo ejecutar Python: {e}"))?;
    if !status.success() {
        return Err(
            "Falló la descarga. Comprueba que el Reel sea público y esté disponible.".into(),
        );
    }
    Ok(())
}

fn entries(text: &str) -> Vec<&str> {
    text.split('[')
        .skip(1)
        .filter_map(|part| part.split_once(']').map(|(link, _)| link.trim()))
        .collect()
}

fn process(source: &str) -> io::Result<bool> {
    let base = env::var_os("REELDROP_DATA")
        .map(|d| std::path::PathBuf::from(d).join("lista.txt"))
        .unwrap_or(env::current_exe()?.with_file_name("lista.txt"));
    let source = source
        .trim_start_matches('\u{feff}')
        .trim()
        .trim_matches('"');
    let text;
    let links = if source.starts_with("https://") {
        vec![source]
    } else {
        text = fs::read_to_string(if source.is_empty() {
            base.clone()
        } else {
            source.into()
        })?;
        entries(&text)
    };
    if links.is_empty() {
        eprintln!("No hay enlaces entre corchetes en la lista.");
        return Ok(false);
    }
    let posts = base.with_file_name("posts.txt");
    let mut errors = 0;
    for (i, link) in links.iter().copied().enumerate() {
        println!("[{}/{}] {link}", i + 1, links.len());
        match parse_url(link) {
            Some(("p", _)) => {
                if !posts.try_exists()?
                    || !fs::read_to_string(&posts)?.lines().any(|line| line == link)
                {
                    writeln!(
                        fs::OpenOptions::new()
                            .create(true)
                            .append(true)
                            .open(&posts)?,
                        "{link}"
                    )?;
                }
                println!("Post registrado en posts.txt");
            }
            Some((_, url)) => {
                if let Err(e) = download(&url) {
                    eprintln!("{e}");
                    errors += 1;
                }
            }
            None => {
                eprintln!("Enlace no valido, omitido.");
                errors += 1;
            }
        }
    }
    println!("Procesados: {}. Errores: {errors}.", links.len());
    Ok(errors == 0)
}

fn main() -> ExitCode {
    let arg = env::args().nth(1);
    let interactive = arg.is_none();
    let input = arg.unwrap_or_else(|| {
        println!("Enter para usar lista.txt, o pega un enlace o la ruta de otro TXT:");
        let mut line = String::new();
        let _ = io::stdin().read_line(&mut line);
        line
    });
    let code = match process(&input) {
        Ok(false) => ExitCode::FAILURE,
        Ok(true) => {
            println!("Listo.");
            ExitCode::SUCCESS
        }
        Err(e) => {
            eprintln!("{e}");
            ExitCode::FAILURE
        }
    };
    if interactive {
        println!("Pulsa Enter para cerrar.");
        let _ = io::stdin().read_line(&mut String::new());
    }
    code
}

#[test]
fn validate_links() {
    assert_eq!(
        parse_url(" https://instagram.com/reels/Ab_1-/?igsh=x ").unwrap(),
        ("reel", "https://www.instagram.com/reel/Ab_1-/".to_string())
    );
    for bad in [
        "https://instagram.com.fake/reel/a",
        "https://instagram.com/reel/",
        "https://instagram.com/reel/a/b",
        "--help",
    ] {
        assert!(parse_url(bad).is_none());
    }
}

#[test]
fn batch() {
    assert_eq!(entries("x[a][ b ],[c]\n[d]"), ["a", "b", "c", "d"]);
    assert_eq!(parse_url("https://instagram.com/p/Test/").unwrap().0, "p");
}
