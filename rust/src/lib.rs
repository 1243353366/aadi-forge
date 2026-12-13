//! Seam spotter + evidence chain (Rust, zero dependencies).
//! General information only, no legal advice. A phrase is observed;
//! meaning is plausible at most. Verdict is always None.
//! Subset of Python patterns; not parity. Input capped at 200k chars.

/// FNV-1a 64-bit. NOT cryptographic; provenance demo only.
/// Python side uses SHA-256 for real hashes.
pub fn fnv1a(data: &[u8]) -> u64 {
    let mut h: u64 = 0xcbf29ce484222325;
    for b in data {
        h ^= *b as u64;
        h = h.wrapping_mul(0x100000001b3);
    }
    h
}

pub fn chain(prev: u64, record: &str) -> u64 {
    let mut buf = prev.to_be_bytes().to_vec();
    buf.extend_from_slice(record.as_bytes());
    fnv1a(&buf)
}

const SEAMS: &[(&str, &str)] = &[
    ("seam:boundary-hugging", "technically"),
    ("seam:boundary-hugging", "to the letter"),
    ("seam:proxy", "on behalf of"),
    ("seam:fragmentation", "each step is legal"),
    ("seam:selective-literalism", "the rule only says"),
];

pub fn spot(text: &str) -> Vec<&'static str> {
    let lower = text
        .chars()
        .take(200_000)
        .collect::<String>()
        .to_lowercase();
    let mut tags: Vec<&'static str> = Vec::new();
    for (tag, phrase) in SEAMS {
        if contains_word_phrase(&lower, phrase) && !tags.contains(tag) {
            tags.push(tag);
        }
    }
    tags
}

fn contains_word_phrase(text: &str, phrase: &str) -> bool {
    text.match_indices(phrase).any(|(i, _)| {
        let before_ok = text[..i]
            .chars()
            .next_back()
            .is_none_or(|c| !c.is_alphanumeric());
        let after_ok = text[i + phrase.len()..]
            .chars()
            .next()
            .is_none_or(|c| !c.is_alphanumeric());
        before_ok && after_ok
    })
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn chain_changes_with_record() {
        assert_ne!(chain(0, "a"), chain(0, "b"));
        assert_eq!(chain(0, "a"), chain(0, "a"));
    }
    #[test]
    fn spot_finds_seams_not_verdicts() {
        let tags = spot("Technically, each step is legal.");
        assert!(tags.contains(&"seam:boundary-hugging"));
        assert!(tags.contains(&"seam:fragmentation"));
        assert!(spot("ordinary precise language").is_empty());
        assert!(spot("photo the letter arrived").is_empty());
        assert!(spot("the rule only saysx").is_empty());
        assert_eq!(fnv1a(b""), 0xcbf29ce484222325);
        assert_eq!(fnv1a(b"a"), 0xaf63dc4c8601ec8c);
    }
}
