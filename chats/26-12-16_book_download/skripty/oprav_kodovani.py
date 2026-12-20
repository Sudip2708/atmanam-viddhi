from pathlib import Path

# Kódování, která se běžně vyskytují u českých textů
CANDIDATE_ENCODINGS = ["utf-8-sig", "utf-8", "cp1250", "iso-8859-2", "cp852"]

# Typické české znaky pro bodování správného dekódování
CZECH_CHARS = set("áčďéěíňóřšťúůýžÁČĎÉĚÍŇÓŘŠŤÚŮÝŽ„“")


def score_text(text: str) -> tuple[int, int]:
    """Vrátí skóre (počet českých znaků, záporný počet problematických znaků)."""
    czech_count = sum(1 for ch in text if ch in CZECH_CHARS)
    # Znak \ufffd () je přímý znak poškozeného kódování; řídicí znaky mimo \r\n\t jsou také podezřelé
    bad_count = text.count("\ufffd") + sum(
        1 for ch in text if ord(ch) < 32 and ch not in "\r\n\t"
    )
    return (czech_count - bad_count * 10, -bad_count)


def detect_best_encoding(raw: bytes) -> tuple[str, str]:
    """Najde nejpravděpodobnější kódování a vrátí (název_kódování, dekódovaný_text)."""
    # Pokud jde o čisté ASCII, žádné převody nejsou třeba
    try:
        ascii_text = raw.decode("ascii")
        return ("ascii", ascii_text)
    except UnicodeDecodeError:
        pass

    best_enc = "utf-8"
    best_text = raw.decode("utf-8", errors="replace")
    best_score = score_text(best_text)

    for enc in CANDIDATE_ENCODINGS:
        try:
            decoded = raw.decode(enc)
        except UnicodeDecodeError:
            continue

        sc = score_text(decoded)
        # Upřednostníme čisté UTF-8, pokud nemá žádné problematické znaky a obsahuje české znaky
        if enc in ("utf-8", "utf-8-sig") and sc[1] == 0 and any(c in decoded for c in CZECH_CHARS):
            return (enc, decoded)

        if sc > best_score:
            best_score = sc
            best_enc = enc
            best_text = decoded

    return (best_enc, best_text)


def main() -> None:
    folder = Path(__file__).resolve().parent
    txt_files = sorted(folder.glob("*.txt"))

    if not txt_files:
        print(f"Ve složce '{folder}' nebyly nalezeny žádné .txt soubory.")
        return

    print(f"Zpracovávám {len(txt_files)} souborů ve složce:\n  {folder}\n")

    for path in txt_files:
        raw = path.read_bytes()
        detected_enc, text = detect_best_encoding(raw)

        # Uložíme sjednoceně jako standardní UTF-8 (bez BOM)
        path.write_text(text, encoding="utf-8", newline="")

        repl_count = text.count("\ufffd")
        status = "OK" if repl_count == 0 else f"POZOR: zbylo {repl_count}x ''"
        print(f"{path.name:<52} | z: {detected_enc:<10} | {status}")

    print("\nHotovo. Všechny .txt soubory byly uloženy v kódování UTF-8.")


if __name__ == "__main__":
    main()