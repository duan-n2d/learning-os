use serde::Serialize;
use serde_yaml_ng::Value;
use std::{
    collections::{BTreeMap, BTreeSet},
    env, fs,
    path::{Path, PathBuf},
    process::ExitCode,
};
use unicode_normalization::UnicodeNormalization;

#[derive(Default, Serialize)]
struct Track {
    decks: usize,
    cards: usize,
    questions: usize,
    learn: usize,
    library: usize,
}
#[derive(Default, Serialize)]
struct Report {
    tracks: BTreeMap<String, Track>,
    duplicate_fronts: BTreeMap<String, Vec<String>>,
    duplicate_stems: BTreeMap<String, Vec<String>>,
    errors: Vec<String>,
}
fn normalize(text: &str) -> String {
    text.nfkc()
        .collect::<String>()
        .to_lowercase()
        .split_whitespace()
        .collect::<Vec<_>>()
        .join(" ")
}
fn files(dir: &Path) -> Result<Vec<PathBuf>, String> {
    if !dir.exists() {
        return Ok(vec![]);
    }
    let mut out = Vec::new();
    for e in fs::read_dir(dir).map_err(|e| format!("{}: {e}", dir.display()))? {
        let p = e.map_err(|e| e.to_string())?.path();
        if p.is_file() {
            out.push(p);
        }
    }
    out.sort();
    Ok(out)
}
fn read_yaml(p: &Path) -> Result<Value, String> {
    let text = fs::read_to_string(p).map_err(|e| format!("{}: {e}", p.display()))?;
    serde_yaml_ng::from_str(text.trim_start_matches('\u{feff}'))
        .map_err(|e| format!("{}: {e}", p.display()))
}
fn check_link(link: &str, source: &Path, root: &Path, errors: &mut Vec<String>) {
    let link = link.split(['?', '#']).next().unwrap_or("");
    let parts: Vec<_> = link.trim_start_matches('/').split('/').collect();
    if parts.len() != 3 || !["library", "learn", "concepts"].contains(&parts[0]) {
        return;
    }
    if parts.iter().any(|p| *p == ".." || *p == ".") {
        errors.push(format!("{}: unsafe link {link}", source.display()));
        return;
    }
    let target = match parts[0] {
        "library" => root.join(format!(
            "content/tracks/{}/library/{}.md",
            parts[1], parts[2]
        )),
        "learn" => root.join(format!(
            "content/tracks/{}/learn/{}.yaml",
            parts[1], parts[2]
        )),
        _ => root.join(format!("content/concepts/{}/{}.yaml", parts[1], parts[2])),
    };
    if !target.is_file() {
        errors.push(format!("{}: broken internal link {link}", source.display()));
    }
}
fn check_text(text: &str, source: &Path, root: &Path, errors: &mut Vec<String>) {
    if text.starts_with('/') {
        check_link(text, source, root, errors);
    }
    // Only repository-relative Markdown destinations; external URLs never trigger network requests.
    for tail in text.split("](").skip(1) {
        let link = tail.split([')', ' ', '\n']).next().unwrap_or("");
        if link.starts_with('/') {
            check_link(link, source, root, errors);
        }
    }
}
fn check_refs(
    doc: &Value,
    source: &Path,
    root: &Path,
    concepts: &BTreeSet<String>,
    errors: &mut Vec<String>,
) {
    match doc {
        Value::Mapping(map) => {
            for (key, value) in map {
                if key.as_str() == Some("concepts") {
                    if let Some(items) = value.as_sequence() {
                        for item in items {
                            if let Some(id) = item.as_str() {
                                if !concepts.contains(id) {
                                    errors.push(format!(
                                        "{}: unknown concept {id}",
                                        source.display()
                                    ));
                                }
                            }
                        }
                    }
                }
                check_refs(value, source, root, concepts, errors);
            }
        }
        Value::Sequence(items) => {
            for item in items {
                check_refs(item, source, root, concepts, errors);
            }
        }
        Value::String(text) => check_text(text, source, root, errors),
        _ => (),
    }
}
fn audit(root: &Path, selected: Option<&str>) -> Result<Report, String> {
    let dir = root.join("content/tracks");
    let mut report = Report::default();
    let mut concepts = BTreeSet::new();
    let concept_dir = root.join("content/concepts");
    if concept_dir.is_dir() {
        for group in fs::read_dir(&concept_dir).map_err(|e| e.to_string())? {
            let group = group.map_err(|e| e.to_string())?;
            if !group.file_type().map_err(|e| e.to_string())?.is_dir() {
                continue;
            }
            for path in files(&group.path())? {
                if path.extension().and_then(|e| e.to_str()) != Some("yaml") {
                    continue;
                }
                match read_yaml(&path) {
                    Ok(doc) => {
                        if let Some(id) = doc["id"].as_str() {
                            concepts.insert(id.to_owned());
                        }
                    }
                    Err(e) => report.errors.push(e),
                }
            }
        }
    }
    let mut fronts: BTreeMap<String, Vec<String>> = BTreeMap::new();
    let mut stems: BTreeMap<String, Vec<String>> = BTreeMap::new();
    let mut tracks: Vec<_> = fs::read_dir(&dir)
        .map_err(|e| format!("{}: {e}", dir.display()))?
        .collect::<Result<Vec<_>, _>>()
        .map_err(|e| e.to_string())?;
    tracks.sort_by_key(|e| e.file_name());
    for entry in tracks {
        if !entry.file_type().map_err(|e| e.to_string())?.is_dir() {
            continue;
        }
        let name = entry.file_name().to_string_lossy().into_owned();
        if selected.is_some_and(|s| s != name) {
            continue;
        }
        let mut counts = Track::default();
        let path = entry.path().join("path.yaml");
        if path.is_file() {
            match read_yaml(&path) {
                Ok(doc) => check_refs(&doc, &path, root, &concepts, &mut report.errors),
                Err(e) => report.errors.push(e),
            }
        }
        for folder in ["decks", "questions", "learn", "library"] {
            for path in files(&entry.path().join(folder))? {
                let ext = path.extension().and_then(|s| s.to_str()).unwrap_or("");
                if folder == "library" {
                    if ext == "md" {
                        counts.library += 1;
                        let text = fs::read_to_string(&path)
                            .map_err(|e| e.to_string())?
                            .replace("\r\n", "\n");
                        check_text(&text, &path, root, &mut report.errors);
                        if let Some(rest) =
                            text.trim_start_matches('\u{feff}').strip_prefix("---\n")
                        {
                            if let Some((header, _)) = rest.split_once("\n---") {
                                match serde_yaml_ng::from_str::<Value>(header) {
                                    Ok(doc) => {
                                        check_refs(&doc, &path, root, &concepts, &mut report.errors)
                                    }
                                    Err(e) => {
                                        report.errors.push(format!("{}: {e}", path.display()))
                                    }
                                }
                            }
                        }
                    }
                    continue;
                }
                if ext != "yaml" && ext != "yml" {
                    continue;
                }
                let doc = match read_yaml(&path) {
                    Ok(v) => v,
                    Err(e) => {
                        report.errors.push(e);
                        continue;
                    }
                };
                check_refs(&doc, &path, root, &concepts, &mut report.errors);
                if folder == "learn" {
                    counts.learn += 1;
                    continue;
                }
                let field = if folder == "decks" {
                    counts.decks += 1;
                    "cards"
                } else {
                    "questions"
                };
                let Some(items) = doc[field].as_sequence() else {
                    report
                        .errors
                        .push(format!("{}: missing {field} array", path.display()));
                    continue;
                };
                for (index, item) in items.iter().enumerate() {
                    let key = if field == "cards" {
                        counts.cards += 1;
                        "front"
                    } else {
                        counts.questions += 1;
                        "stem"
                    };
                    let Some(text) = item[key].as_str().filter(|s| !s.trim().is_empty()) else {
                        report.errors.push(format!(
                            "{}#{}: missing {key}",
                            path.display(),
                            index + 1
                        ));
                        continue;
                    };
                    let label = format!(
                        "{name}/{folder}/{}#{}",
                        path.file_name().unwrap().to_string_lossy(),
                        index + 1
                    );
                    let map = if key == "front" {
                        &mut fronts
                    } else {
                        &mut stems
                    };
                    map.entry(format!("{name}:{}", normalize(text)))
                        .or_default()
                        .push(label);
                }
            }
        }
        report.tracks.insert(name, counts);
    }
    if report.tracks.is_empty() {
        return Err("No matching tracks found".into());
    }
    report.duplicate_fronts = fronts.into_iter().filter(|(_, v)| v.len() > 1).collect();
    report.duplicate_stems = stems.into_iter().filter(|(_, v)| v.len() > 1).collect();
    Ok(report)
}
fn run() -> Result<bool, String> {
    let mut args = env::args().skip(1);
    let mut root = PathBuf::from(".");
    let mut track = None;
    let mut check = false;
    while let Some(arg) = args.next() {
        match arg.as_str() {
            "--root" => root = args.next().ok_or("--root requires a path")?.into(),
            "--track" => track = Some(args.next().ok_or("--track requires an id")?),
            "--check" => check = true,
            "--help" | "-h" => {
                println!(
                    "content-audit [--root PROJECT] [--track ID] [--check]\nRead-only inventory and normalized duplicate audit. --check fails on duplicates or invalid YAML. Does not replace npm run validate."
                );
                return Ok(true);
            }
            _ => return Err(format!("Unknown argument: {arg}")),
        }
    }
    let report = audit(&root, track.as_deref())?;
    let passed = report.errors.is_empty()
        && (!check || (report.duplicate_fronts.is_empty() && report.duplicate_stems.is_empty()));
    println!(
        "{}",
        serde_json::to_string_pretty(&report).map_err(|e| e.to_string())?
    );
    Ok(passed)
}
fn main() -> ExitCode {
    match run() {
        Ok(true) => ExitCode::SUCCESS,
        Ok(false) => ExitCode::FAILURE,
        Err(e) => {
            eprintln!("{e}");
            ExitCode::from(2)
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn normalizes_case_spacing_and_width() {
        assert_eq!(normalize("  ＡＢＣ\nHello  "), "abc hello");
    }
    #[test]
    fn preserves_language_accents() {
        assert_ne!(normalize("ma"), normalize("má"));
    }
    #[test]
    fn yaml_bom_and_invalid_input() {
        let dir = env::temp_dir().join(format!("content-audit-test-{}", std::process::id()));
        fs::create_dir_all(&dir).unwrap();
        let path = dir.join("test.yaml");
        fs::write(&path, "\u{feff}cards: []").unwrap();
        assert!(read_yaml(&path).is_ok());
        fs::write(&path, "cards: [").unwrap();
        assert!(read_yaml(&path).is_err());
        fs::remove_file(path).unwrap();
        fs::remove_dir(dir).unwrap();
    }
    #[test]
    fn missing_root_fails() {
        assert!(audit(Path::new("does-not-exist-content-audit"), None).is_err());
    }
    #[test]
    fn reports_unknown_concepts_and_missing_internal_links() {
        let doc: Value = serde_yaml_ng::from_str(
            "concepts: [ai/missing]\nguide: '[Read](/library/test/no-such-article)'\n",
        )
        .unwrap();
        let mut errors = Vec::new();
        check_refs(
            &doc,
            Path::new("fixture.yaml"),
            Path::new("does-not-exist-content-audit"),
            &BTreeSet::new(),
            &mut errors,
        );
        assert_eq!(errors.len(), 2);
        assert!(errors.iter().any(|e| e.contains("unknown concept")));
        assert!(errors.iter().any(|e| e.contains("broken internal link")));
    }
    #[test]
    fn ignores_external_links_and_index_routes() {
        let mut errors = Vec::new();
        check_text(
            "[web](https://example.com/library/x/y) [index](/library)",
            Path::new("fixture.md"),
            Path::new("."),
            &mut errors,
        );
        assert!(errors.is_empty());
    }
}
