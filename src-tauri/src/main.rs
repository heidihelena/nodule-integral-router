use std::io::Write;
use std::path::PathBuf;
use std::process::{Command, Stdio};

#[tauri::command]
fn route_case_json(input: String) -> Result<String, String> {
    let root = repo_root().map_err(|err| err.to_string())?;
    let script = root.join("scripts").join("route_case_stdin.py");
    let source = root.join("src");

    let mut child = Command::new("python3")
        .arg(script)
        .env("PYTHONPATH", source)
        .stdin(Stdio::piped())
        .stdout(Stdio::piped())
        .stderr(Stdio::piped())
        .spawn()
        .map_err(|err| format!("failed to start python core: {err}"))?;

    if let Some(stdin) = child.stdin.as_mut() {
        stdin
            .write_all(input.as_bytes())
            .map_err(|err| format!("failed to pass case JSON to python core: {err}"))?;
    }

    let output = child
        .wait_with_output()
        .map_err(|err| format!("failed to read python core output: {err}"))?;

    if output.status.success() {
        String::from_utf8(output.stdout).map_err(|err| err.to_string())
    } else {
        Err(String::from_utf8_lossy(&output.stderr).to_string())
    }
}

fn repo_root() -> Result<PathBuf, std::io::Error> {
    let current = std::env::current_dir()?;
    if current.file_name().is_some_and(|name| name == "src-tauri") {
        Ok(current
            .parent()
            .map(PathBuf::from)
            .unwrap_or_else(|| current.clone()))
    } else {
        Ok(current)
    }
}

fn main() {
    tauri::Builder::default()
        .invoke_handler(tauri::generate_handler![route_case_json])
        .run(tauri::generate_context!())
        .expect("error while running tauri application");
}

