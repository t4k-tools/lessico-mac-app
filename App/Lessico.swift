import Foundation
import SQLite3

enum Direction: String, CaseIterable, Identifiable, Sendable {
    case both = "Entrambe", latin = "Latino → IT", italian = "Italiano → LA"
    var id: String { rawValue }
}

func normalized(_ text: String, latin: Bool = true) -> String {
    // La maggior parte delle celle latine è già in minuscolo ASCII.
    let bytes = text.utf8
    if bytes.allSatisfy({ (97...122).contains($0) }) {
        guard latin && (bytes.contains(106) || bytes.contains(118)) else { return text }
        return String(decoding: bytes.map { $0 == 106 ? 105 : ($0 == 118 ? 117 : $0) }, as: UTF8.self)
    }
    let base = text.trimmingCharacters(in: .whitespacesAndNewlines).lowercased()
        .folding(options: .diacriticInsensitive, locale: Locale(identifier: "it_IT"))
        .replacingOccurrences(of: "æ", with: "ae")
        .replacingOccurrences(of: "œ", with: "oe")
        .replacingOccurrences(of: "’", with: "'")
    return latin ? base.replacingOccurrences(of: "j", with: "i")
        .replacingOccurrences(of: "v", with: "u") : base
}

// Conserva gli apostrofi interni e le quantità vocaliche per l’ordinamento.
func searchText(_ value: String) -> String {
    let raw = value.split(whereSeparator:\.isWhitespace).joined(separator:" ")
    let punctuation = CharacterSet(charactersIn: ".,;:!?…«»“”()[]{}\" ")
    var word = raw.trimmingCharacters(in:punctuation)
    if word.count > 1, let start=word.first, let end=word.last,
       "'‘".contains(start), "'’".contains(end) {
        word = String(word.dropFirst().dropLast()).trimmingCharacters(in:punctuation)
    }
    return word.isEmpty ? raw : word
}

private func spelling(_ text: String) -> String {
    text.lowercased().precomposedStringWithCanonicalMapping.replacingOccurrences(of:"’",with:"'")
}

struct Entry: Identifiable, Hashable, Sendable {
    let id, lemma, category, gloss: String
    let local: Bool
    let rank: Int
    let query: String
    let matchesForm: Bool
    var sourceLabel: String? {
        if rank==1 && matchesForm { return "Italiano e forma latina" }
        switch rank {
        case -1, 1: return "Italiano → latino"
        case 3: return "Inizia con · latino"
        case 4: return "Inizia con · italiano"
        case 2: return "\(query) → \(lemma)"
        default: return nil
        }
    }
}

struct Card: Decodable, Sendable {
    struct Table: Decodable, Sendable {
        struct Row: Decodable, Sendable {
            let label, singular, plural: String
        }
        let title: String
        let rows: [Row]
    }
    struct Example: Decodable, Sendable {
        let label, latin, italian, why, focus: String
    }
    struct Lesson: Decodable, Sendable {
        let title, rule, latin, italian, source, url: String
    }
    let grammar: [Lesson]
    let examples: [Example]
    let infinitive: String?
    let passageAlternatives: [String]?
    let additional: [String:[String]]?
    let note, paradigm, guide: String
    let sections: [Table]
    func readings(for query: String) -> [String] {
        let term = normalized(query)
        var lines: [String] = []
        for table in sections {
            for row in table.rows {
                for (word, number) in [(row.singular,"singolare"),(row.plural,"plurale")] where word != "—" && normalized(word)==term {
                    let title = table.title.components(separatedBy:" · ").first ?? ""
                    let prefix = title.lowercased().contains("declinazione") ? "" : title + " · "
                    lines.append(prefix + row.label + " " + number)
                }
            }
        }
        if let infinitive, normalized(infinitive)==term { lines.append("Infinito presente") }
        lines.append(contentsOf: additional?[term] ?? [])
        return lines
    }
}

struct Passage: Sendable {
    let ref, head, author, latin, focus: String
    let direct: Bool
}

struct Detail: Sendable {
    let cases: [Card.Example]
    let passage: Passage?
    let passageUnavailable, passagesPartial: Bool
    let glosses: [Entry]
    let card: Card?
    let forms: [String]
}

struct ItalianArticle: Decodable, Sendable {
    struct Sense: Decodable, Sendable {
        let label, text, example: String
        let origin: String?
        let url: URL?
    }
    func orderedSenses(for category: String) -> [Sense] {
        guard let pos=category.split(separator:" ").first, !senses.contains(where: { $0.origin != nil }) else { return senses }
        func matches(_ s: Sense) -> Bool { s.label.lowercased().split(separator:" ").first == pos }
        return senses.filter(matches) + senses.filter { !matches($0) }
    }
    let word, origin: String
    let originURL: URL?
    let senses: [Sense]
    let notes: [String]
    let wiki: Bool
    let url: URL
}

struct ItalianLookup: Sendable {
    let direct: Bool
    let articles: [ItalianArticle]
}

enum ArchiveError: Error { case unavailable, invalid }

private final class Database {
    let handle: OpaquePointer
    init(_ url: URL?) throws {
        var connection: OpaquePointer?
        guard let url, sqlite3_open_v2(url.path, &connection, SQLITE_OPEN_READONLY, nil) == SQLITE_OK,
              let db = connection else {
            sqlite3_close(connection)
            throw ArchiveError.unavailable
        }
        handle = db
    }
    deinit { sqlite3_close(handle) }

    func rows(_ sql: String, _ params: [String] = []) throws -> [[String]] {
        var ptr: OpaquePointer?
        guard sqlite3_prepare_v2(handle, sql, -1, &ptr, nil) == SQLITE_OK, let statement = ptr else {
            throw ArchiveError.invalid
        }
        defer { sqlite3_finalize(statement) }
        let transient = unsafeBitCast(-1, to: sqlite3_destructor_type.self)
        for (i,p) in params.enumerated() {
            guard sqlite3_bind_text(statement, Int32(i+1), p, -1, transient) == SQLITE_OK else {
                throw ArchiveError.invalid
            }
        }
        var result: [[String]] = []
        while true {
            try Task.checkCancellation()
            switch sqlite3_step(statement) {
            case SQLITE_DONE: return result
            case SQLITE_ROW:
                result.append((0..<sqlite3_column_count(statement)).map { i in
                    sqlite3_column_text(statement,i).map { String(cString: $0) } ?? ""
                })
            default: throw ArchiveError.invalid
            }
        }
    }
}

// Il solo proprietario della connessione SQLite è questo actor.
actor Lexicon {
    static let shared = Lexicon(url: Bundle.main.url(forResource: "dizionario", withExtension: "sqlite"))
    private let url: URL?
    private var connection: Database?
    init(url: URL?) { self.url = url }
    private func db() throws -> Database {
        if let connection { return connection }
        let fresh = try Database(url)
        connection = fresh
        return fresh
    }
    private func entry(_ row: [String], query: String = "") -> Entry {
        Entry(id:row[0], lemma:row[1], category:row[2], gloss:row[3],
              local:row[4]=="1", rank:Int(row[5]) ?? 0, query:query,
              matchesForm:(!query.isEmpty && row[5]=="0") || row[5]=="2" || (row.count>6 && row[6]=="1"))
    }

    func lemmaCount() throws -> Int {
        let count = try db().rows("SELECT valore FROM metadati WHERE nome='lemmi'").first?.first
        guard let count, let value = Int(count) else { throw ArchiveError.invalid }
        return value
    }

    func italianTitles(_ text: String) throws -> [String] {
        let query = String(searchText(text).prefix(120))
        guard !query.isEmpty else { return [] }
        let rows = try db().rows("SELECT lemma,grafia FROM titoli_it WHERE chiave=? ORDER BY lemma",
                                 [normalized(query,latin:false)])
        let exact = rows.filter { $0[1] == spelling(query) }
        return (exact.isEmpty ? rows : exact).map { $0[0] }
    }

    func italian(_ translation: String, byTitle: Bool = false) throws -> ItalianLookup {
        let sql = byTitle ? "SELECT 1,contenuto FROM italiano WHERE lemma=?" : """
            SELECT t.diretta, i.contenuto FROM traduzioni t
            JOIN italiano i ON i.lemma=t.lemma
            WHERE t.testo=? ORDER BY t.posizione
            """
        let rows = try db().rows(sql,[translation])
        let decoder=JSONDecoder()
        return ItalianLookup(direct:rows.first?.first=="1", articles:try rows.map {
            try decoder.decode(ItalianArticle.self, from:Data($0[1].utf8))
        })
    }

    func search(_ text: String, direction: Direction, limit: Int = 40) throws -> [Entry] {
        try Task.checkCancellation()
        let database = try db()
        let input = String(searchText(text).prefix(120))
        let exact = spelling(input)
        let la = normalized(input), it = normalized(input, latin:false)
        let count = max(1,limit)
        if la.isEmpty {
            return try database.rows("""
                SELECT id,lemma,categoria,italiano,glossa_locale,0 FROM voci
                ORDER BY frequenza DESC,id LIMIT \(count)
                """).map { entry($0) }
        }
        var parts: [String] = [], args: [String] = []
        // Gli intervalli sono confrontati sull'indice binario, senza interpretare % o _ come caratteri jolly.
        if direction != .italian {
            parts.append("""
                SELECT voce, CASE WHEN chiave=? THEN tipo*2 ELSE 3 END AS priorita, 0 AS precisa
                FROM indice WHERE lingua='la' AND chiave>=? AND chiave<? AND (tipo=0 OR chiave=?)
                """)
            args += [la,la,la+"\u{10ffff}",la]
        }
        if direction != .latin {
            parts.append("""
                SELECT voce, CASE WHEN chiave=? AND ?<>? AND replace(lower(testo),'’',char(39))=? THEN -1
                                  WHEN chiave=? THEN 1 ELSE 4 END AS priorita,
                       replace(lower(testo),'’',char(39))=? AS precisa
                FROM indice WHERE lingua='it' AND chiave>=? AND chiave<?
                    AND (tipo=0 OR (tipo=2 AND chiave=? AND testo=?))
                """)
            args += [it,exact,it,exact,it,exact,it,it+"\u{10ffff}",it,exact]
        }
        let sql = """
            WITH candidati AS (\(parts.joined(separator:" UNION ALL "))),
            migliori AS (SELECT voce, MIN(priorita) AS p, MAX(priorita=2) AS forma, MAX(precisa) AS esatta FROM candidati GROUP BY voce)
            SELECT v.id,lemma,categoria,italiano,glossa_locale,p,forma FROM migliori m
            JOIN voci v ON v.id=m.voce
            ORDER BY p, CASE WHEN p=0 AND marcata=? THEN 0 ELSE 1 END,
                CASE WHEN p=1 THEN esatta ELSE 0 END DESC, glossa_locale DESC, CASE WHEN p IN (-1,1) AND prima_it=? THEN 0 ELSE 1 END,
                frequenza DESC,v.id LIMIT \(count)
            """
        return try database.rows(sql,args+[exact,it]).map { entry($0,query:input) }
    }

    func entries(_ ids: [String]) throws -> [Entry] {
        let database = try db()
        var values: [String:Entry] = [:]
        for offset in stride(from:0,to:ids.count,by:250) {
            let chunk = Array(ids.dropFirst(offset).prefix(250))
            let marks = chunk.map { _ in "?" }.joined(separator:",")
            let rows = try database.rows("SELECT id,lemma,categoria,italiano,glossa_locale,0 FROM voci WHERE id IN (\(marks))",chunk)
            for row in rows { values[row[0]] = entry(row) }
        }
        return ids.compactMap { values[$0] }
    }

    private var cases: [Card.Example]?
    private var passages: [String:Passage]?
    private var passagesUnavailable = false
    private var passagesPartial = false
    private func passage(_ id: String) throws -> Passage? {
        if let passages { return passages[id] }
        guard let directory=url?.deletingLastPathComponent() else { return nil }
        let source = directory.lastPathComponent == "dati"
            ? directory.deletingLastPathComponent().appendingPathComponent("fonti/perseus")
            : directory
        let text = String(decoding:try Data(contentsOf:source.appendingPathComponent("passi.tsv")),as:UTF8.self)
        let ids = Set(try db().rows("SELECT id FROM voci").map { $0[0] })
        var items: [String:Passage] = [:]
        for line in text.split(whereSeparator:\.isNewline) {
            let f=line.split(separator:"\t",omittingEmptySubsequences:false).map(String.init)
            guard f.count==7, !line.contains("\u{fffd}"), f.allSatisfy({ !$0.trimmingCharacters(in:.whitespaces).isEmpty }),
                  ids.contains(f[0]), items[f[0]] == nil, f[6]=="0" || f[6]=="1",
                  f[1].range(of:"^n[0-9]+[a-z]?$",options:.regularExpression) != nil,
                  f[4].split(whereSeparator:{ !$0.isLetter }).contains(Substring(f[5])) else {
                passagesPartial = true
                continue
            }
            items[f[0]]=Passage(ref:f[1],head:f[2],author:f[3],latin:f[4],focus:f[5],direct:f[6]=="1")
        }
        guard !items.isEmpty else { throw ArchiveError.invalid }
        passages=items
        return items[id]
    }

    private func glossary(_ passage: Passage, excluding id: String) throws -> [Entry] {
        let database=try db()
        var seen=Set<String>(), results=[Entry]()
        for token in passage.latin.split(whereSeparator:{ !$0.isLetter }) {
            let word=String(token), key=normalized(word)
            if key==normalized(passage.focus) || !seen.insert(key).inserted { continue }
            let rows=try database.rows("""
                SELECT v.id,lemma,categoria,italiano,glossa_locale,MIN(tipo)*2 AS priority
                FROM indice i JOIN voci v ON v.id=i.voce
                WHERE i.lingua='la' AND i.chiave=? AND v.id<>? GROUP BY v.id
                ORDER BY priority, frequenza DESC,v.id LIMIT 2
                """,[key,id])
            results += rows.map { entry($0,query:word) }
        }
        return results
    }
    func detail(_ id: String) throws -> Detail {
        let database = try db()
        let json = try database.rows("SELECT contenuto FROM schede WHERE voce=?",[id]).first?.first
        let card = try json.map { try JSONDecoder().decode(Card.self, from:Data($0.utf8)) }
        let forms = try database.rows("SELECT testo FROM indice WHERE voce=? AND lingua='la' AND tipo=1 ORDER BY testo",[id])
        // Un allegato assente o una riga non valida non devono nascondere la scheda SQLite.
        var quote: Passage?
        if !passagesUnavailable {
            do { quote = try passage(id) }
            catch is CancellationError { throw CancellationError() }
            catch { passagesUnavailable = true }
        }
        let glosses = try quote.map { try glossary($0,excluding:id) } ?? []
        let nominal=card?.sections.first?.rows.first?.label=="Nominativo"
        if nominal && cases==nil {
            let text=try database.rows("SELECT valore FROM metadati WHERE nome='casi'").first?.first ?? "[]"
            cases=try JSONDecoder().decode([Card.Example].self,from:Data(text.utf8))
        }
        return Detail(cases:nominal ? (cases ?? []) : [],passage:quote,passageUnavailable:passagesUnavailable,passagesPartial:passagesPartial,glosses:glosses,card:card,forms:forms.map{$0[0]})
    }
}

struct Library: Equatable, Codable {
    static let key = "lessico.library.1"
    static func restore() -> Library {
        guard let data = UserDefaults.standard.data(forKey:key),
              let saved = try? JSONDecoder().decode(Library.self, from:data) else { return Library() }
        return saved
    }
    func save() {
        if let data = try? JSONEncoder().encode(self) { UserDefaults.standard.set(data,forKey:Self.key) }
    }

    private(set) var favorites: [String] = []
    private(set) var history: [String] = []
    mutating func toggle(_ id: String) {
        if let index = favorites.firstIndex(of:id) { favorites.remove(at:index) }
        else { favorites.insert(id,at:0) }
    }
    mutating func visit(_ id: String) {
        history.removeAll { $0 == id }
        history.insert(id,at:0)
        history = Array(history.prefix(60))
    }
    mutating func clear() { history = [] }
}
