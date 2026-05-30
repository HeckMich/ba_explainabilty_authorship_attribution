import requests
import time
import pandas as pd
import re
import unicodedata
import random
import hashlib


# Konfiguration: 10 Autoren mit je 10 Büchern
# Format: 'Autor': [Liste von Gutenberg IDs]
AUTOREN_BUECHER = {
    'Charles Dickens': [
        730,  # Oliver Twist
        766,  # David Copperfield
        1400,  # Great Expectations
        98,  # A Tale of two Cities
        1023,  # Bleak House
        786,  # Hard times
        963,  # Little Dorrit
        580,  # The Pickwick Papers
        883,  # Our Mutual Friend
        700  # The old curiosity shop
    ],
    'George Eliot': [
        145,  # Middlemarch
        550,  # Silas Marner
        507,  # Adam Bede
        6688,  # The Mill on the Floss
        7469,  # Daniel Deronda
        24020,  # Romola
        40882,  # Felix Holt, the Radical
        2165,  # The Lifted Veil
        2171,  # Brother Jacob
        17780  # Scenes of Clerical Life
    ],
    'Thomas Hardy': [
        110,  # Tess of the d'Ubervilles
        153,  # Jude the Obscure
        27,  # Far from the Madding Crowd
        143,  # The Mayor of Casterbridge
        17500,  # The Return of the Native
        482,  # The Woodlanders
        224,  # A Pair of Blue Eyes
        2662,  # Under the Greenwood Tree
        3326,  # The Well-Beloved
        3146  # Two on a Tower
    ],

    'George Gissing': [
        1709,  # New Grub Street
        4313,  # The Odd Women
        4301,  # The Nether World
        4309,  # Demos
        4297,  # Eve's Ransom
        4299,  # The Whirlpool
        4305,  # The Unclassed
        4307,  # In the Year of Jubilee
        1463,  # The Private Papers of Henry Ryecroft
        4311  # The Emancipated
    ],
    'Henry James': [
        2833,  # The Portrait of a Lady - Vol 1
        2834,  # The Portrait of a Lady - Vol 2
        209,  # The Turn of the Screw
        208,  # Daisy Miller
        4264,  # The Golden Bowl
        29452,  # The Wings of the Dove - Vol 1
        19717,  # The Bostonians - Vol 1
        2870,  # Washington Square
        19718,  # The Bostonians - Vol 2
        7118  # What Maisie Knew
    ],
    'Mark Twain': [
        74,  # The Adventures of Tom Sawyer
        76,  # Adventures of Huckleberry Finn
        91,  # Tom Sawyer Abroad
        102,  # Pudd'nhead Wilson
        86,  # A Connecticut Yankee in King Arthur's Court
        1837,  # The Prince and the Pauper
        2874,  # Personal Recollections of Joan of Arc - Vol 1
        93,  # Tom Sawyer, Detective
        1086,  # A Horse's Tale
        2875  # Personal Recollections of Joan of Arc - Vol 2
    ],

    'Edith Wharton': [
        541,  # The Age of Innocence
        284,  # The House of Mirth
        4517,  # Ethan Frome
        11052,  # The Custom of the Country
        283,  # The Reef
        166,  # Summer
        4327,  # The Valley of Decision
        1263,  # The Glimpses of the Moon
        72573,  # The Mother's Recompense
        61290  # The Old Maid
    ],
    'Jack London': [
        215,  # The Call of the Wild
        910,  # White Fang
        1056,  # Martin Eden
        1074,  # The Sea-Wolf
        1164,  # The Iron Heel
        1449,  # The Valley of the Moon
        746,  # Burning Daylight
        1162,  # The Jacket (The Star Rover)
        318,  # John Barleycorn
        6455  # The Little Lady of the Big House
    ],
    'Upton Sinclair': [
        140,  # The Jungle
        7522,  # King Coal
        70379,  # Oil!
        5421,  # The Metropolis
        5829,  # The Moneychangers
        5961,  # Samuel the Seeker
        61984,  # Sylvia
        5807,  # Sylvia's Marriage
        5677,  # Jimmie Higgins
        5776  # 100%: The Story of a Patriot
    ],
    'William Dean Howells': [
        154,  # The Rise of Silas Lapham
        4600,  # A Hazard of New Fortunes — Complete
        8203,  # A Modern Instance
        7410,  # The Minister's Charge
        3404,  # April Hopes
        7502,  # Annie Kilburn
        30108,  # The Quality of Mercy
        4645,  # The Landlord at Lion's Head
        3362,  # The Kentons
        3365  # Their Wedding Journey
    ]
}


def download_buch(gutenberg_id):
    """
    Lädt ein Buch von Project Gutenberg herunter und gibt den Text zurück
    """
    # Project Gutenberg Mirrors - probiere verschiedene URLs
    urls = [
        f"https://www.gutenberg.org/cache/epub/{gutenberg_id}/pg{gutenberg_id}.txt",
        f"https://www.gutenberg.org/files/{gutenberg_id}/{gutenberg_id}-0.txt",
        f"https://www.gutenberg.org/files/{gutenberg_id}/{gutenberg_id}.txt"
    ]

    for url in urls:
        try:
            print(f"  Versuche: {url}")
            response = requests.get(url, timeout=30)
            if response.status_code == 200:
                print(f"  ✓ Erfolgreich heruntergeladen")
                return response.text
        except Exception as e:
            print(f"  Fehler bei {url}: {str(e)}")
            continue

    print(f"  ✗ Konnte Buch {gutenberg_id} nicht herunterladen")
    return None


def bereinige_gutenberg_text(text):
    """
    Entfernt Gutenberg-spezifische Header und Footer
    """
    if not text:
        return ""

    # Suche nach typischen Gutenberg-Markern
    start_marker = "*** START OF"
    end_marker = "*** END OF"

    start_idx = text.find(start_marker)
    if start_idx != -1:
        # Finde das Ende der Header-Zeile
        start_idx = text.find('\n', start_idx) + 1
        text = text[start_idx:]

    end_idx = text.find(end_marker)
    if end_idx != -1:
        text = text[:end_idx]

    return text.strip()


def anonymize_author(text, author, placeholder='[AUTOR]'):
    """
    Verschleiert Vorkommen des Autorennamens im Fließtext.
    """
    if not text or not author:
        return text

    def remove_diacritics(s: str) -> str:
        nkfd = unicodedata.normalize('NFKD', s)
        return ''.join([c for c in nkfd if not unicodedata.combining(c)])

    author = author.strip()
    parts = [p for p in re.split(r"\s+", author) if p]

    literal_variants = set()
    regex_variants = set()

    # Basis-Literale
    literal_variants.add(author)
    literal_variants.add(author.lower())
    author_no_acc = remove_diacritics(author)
    literal_variants.add(author_no_acc)
    literal_variants.add(author_no_acc.lower())

    if parts:
        last = parts[-1]
        literal_variants.add(last)
        literal_variants.add(last.lower())
        literal_variants.add(remove_diacritics(last))
        literal_variants.add(remove_diacritics(last).lower())

        # Voller Name als Literal (mit normalisiertem Leerzeichen)
        full_name = " ".join(parts)
        literal_variants.add(full_name)
        literal_variants.add(full_name.lower())

        # Initialen-Muster: explizit als Regex (z. B. "C. Dickens" oder "C Dickens")
        initials = r"\\.?\\s*".join([re.escape(p[0]) for p in parts if p])
        if initials:
            # Beispielresultat: '\\.?\\s*C\\.?\\s*Dickens' (als raw-string-Pattern)
            # Wir bauen hier ein echtes Regex-Pattern (nicht escaped), damit \s und \. funktionieren
            initials_pattern = r"" + r"\.?\s*".join([re.escape(p[0]) for p in parts if p]) + r"\.?\s*" + re.escape(last)
            regex_variants.add(initials_pattern)

    # Possessive und einfache Anhängsel: wir behandeln sie über ein optionales Suffix im Pattern
    poss_suffix = r"(?:'s|’s|['’])?"

    # Jetzt anwenden: zuerst die längeren Literal-Varianten (deterministischere Ersetzung)
    # Verwende lookarounds, damit nur ganze Namen/Tokens ersetzt werden
    result = text

    # Sortiere Literale nach Länge absteigend
    for lit in sorted([l for l in literal_variants if l], key=len, reverse=True):
        # Baue Pattern: (?<!\w)<escaped_literal>(?:'s|’s|['’])?(?!\w)
        pat = r"(?<!\w)" + re.escape(lit) + poss_suffix + r"(?!\w)"
        try:
            result = re.sub(pat, placeholder, result, flags=re.IGNORECASE)
        except re.error:
            # Fallback: einfache Literal-Replacement (sollte selten passieren)
            result = result.replace(lit, placeholder)

    # Jetzt die regex-Varianten (z. B. Initialen)
    for pat_body in regex_variants:
        pat = r"(?<!\w)" + pat_body + poss_suffix + r"(?!\w)"
        try:
            result = re.sub(pat, placeholder, result, flags=re.IGNORECASE)
        except re.error:
            # Falls das Regex scheitert, überspringen (sollte nicht passieren)
            continue

    return result


def erstelle_datensatz_csv(train_file='gutenberg_train.csv', val_file='gutenberg_val.csv', test_file='gutenberg_test.csv'):
    """
    Erstellt den kompletten Datensatz und schreibt drei separate CSVs:
    - train_file: 8 Bücher pro Autor
    - val_file: 1 Buch pro Autor
    - test_file: 1 Buch pro Autor

    Die Zuweisung erfolgt deterministisch: für jeden Autor wird die Liste der Buch-IDs
    mit einem stabilen Seed (aus dem Autorennamen abgeleitet) gemischt.
    """
    train_data = []
    val_data = []
    test_data = []
    statistik = {'erfolg': 0, 'fehler': 0}

    for autor, buch_ids in AUTOREN_BUECHER.items():
        print(f"\n{'=' * 60}")
        print(f"Lade Bücher von {autor}...")
        print(f"{'=' * 60}")

        # Deterministisches, aber von Autor abhängiges Shuffling
        m = hashlib.md5(autor.encode('utf-8'))
        seed = (int(m.hexdigest(), 16) % (2 ** 32)) ^ 42
        rng = random.Random(seed)
        ids = list(buch_ids)
        rng.shuffle(ids)

        # Erwartet genau 10 IDs; defensiv behandeln wir kürzere/ längere Listen
        train_ids = ids[:8]
        val_ids = ids[8:9]
        test_ids = ids[9:10]

        for i, buch_id in enumerate(ids, 1):
            print(f"\n[{i}/{len(ids)}] Buch ID: {buch_id}")

            # Download
            text = download_buch(buch_id)

            if text:
                # Bereinige Text
                text_bereinigt = bereinige_gutenberg_text(text)

                # ANONYMISIERUNG: Autorennamen im Fließtext verschleiern
                text_bereinigt = anonymize_author(text_bereinigt, autor)

                record = {
                    'autor': autor,
                    'gutenberg_id': buch_id,
                    'text': text_bereinigt,
                    'text_laenge': len(text_bereinigt),
                    'woerter': len(text_bereinigt.split())
                }

                # An den jeweiligen Split anhängen
                if buch_id in train_ids:
                    train_data.append(record)
                elif buch_id in val_ids:
                    val_data.append(record)
                elif buch_id in test_ids:
                    test_data.append(record)
                else:
                    # Falls mehr als 10 Bücher vorhanden sind: standardmäßig ins Training
                    train_data.append(record)

                statistik['erfolg'] += 1
                print(f"  ✓ Text bereinigt: {len(text_bereinigt)} Zeichen, {len(text_bereinigt.split())} Wörter")
            else:
                statistik['fehler'] += 1

            # Pause zwischen Downloads (höflich gegenüber dem Server)
            time.sleep(2)

    # DataFrames erstellen und speichern
    df_train = pd.DataFrame(train_data)
    df_val = pd.DataFrame(val_data)
    df_test = pd.DataFrame(test_data)

    df_train.to_csv(train_file, index=False)
    df_val.to_csv(val_file, index=False)
    df_test.to_csv(test_file, index=False)

    # Zusammenfassung
    print(f"\n{'=' * 60}")
    print(f"ZUSAMMENFASSUNG")
    print(f"{'=' * 60}")
    print(f"Erfolgreich heruntergeladen: {statistik['erfolg']}")
    print(f"Fehler: {statistik['fehler']}")
    print(f"Gesamt: {statistik['erfolg'] + statistik['fehler']}")
    print(f"\nDatensatz gespeichert als: {train_file}, {val_file}, {test_file}")
    print(f"Anzahl Bücher (Train): {len(df_train)}")
    print(f"Anzahl Bücher (Val): {len(df_val)}")
    print(f"Anzahl Bücher (Test): {len(df_test)}")
    print(f"\nVerteilung pro Autor (Train):")
    if not df_train.empty:
        print(df_train['autor'].value_counts())
    print(f"\nDurchschnittliche Textlänge (Train): {df_train['text_laenge'].mean() if not df_train.empty else 0:.0f} Zeichen")
    print(f"Durchschnittliche Anzahl Wörter (Train): {df_train['woerter'].mean() if not df_train.empty else 0:.0f}")

    # Zeige Beispiel, falls vorhanden
    if not df_train.empty:
        print(f"\n{'=' * 60}")
        print("Beispiel (erste 300 Zeichen) aus Train:")
        print(f"{'=' * 60}")
        beispiel = df_train.iloc[0]
        print(f"Autor: {beispiel['autor']}")
        print(f"Gutenberg ID: {beispiel['gutenberg_id']}")
        print(f"Text: {beispiel['text'][:300]}...")


if __name__ == "__main__":
    print("Project Gutenberg Datensatz Downloader (CSV-Version)")
    print("=" * 60)
    erstelle_datensatz_csv('gutenberg_train.csv', 'gutenberg_val.csv', 'gutenberg_test.csv')
