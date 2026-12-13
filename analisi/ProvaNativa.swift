import Foundation

// Avviare dalla radice del progetto. Il guasto simulato usa una copia temporanea.
@main
struct ProvaNativa {
    static func main() async throws {
        let db = URL(fileURLWithPath: "dati/dizionario.sqlite")
        let engine = Lexicon(url: db)
        let italian = [
            "poiche", "poiché", "percio", "perciò", "diversita", "diversità",
            "citta", "città", "la", "là", "piu tardi", "più tardi", "è", "sono"
        ]
        for q in italian {
            print("it", q, try await engine.search(q, direction: .italian, limit: 3).map(\.id))
        }

        print("Query latina, ID, priorità, matchesForm e numero di letture disponibili")
        let probes = [
            ("victis", "vinco"), ("puella", "puella"), ("puellae", "puella"),
            ("bellum", "bellum"), ("bellum", "bellus"), ("rex", "rex"),
            ("amabat", "amo"), ("domi", "domus"), ("amavissent", "amo"),
            ("se", "se"), ("fuerant", "sum"), ("sunt", "sum"), ("me", "ego"),
            ("erunt", "sum"), ("inquit", "inquam"), ("memineram", "memini"),
            ("oderam", "odi"), ("mecum", "ego")
        ]
        for (q, id) in probes {
            let hits = try await engine.search(q, direction: .latin)
            guard let hit = hits.first(where: { $0.id == id }),
                  let card = try await engine.detail(id).card else {
                print("assente", id, q)
                continue
            }
            print("la", q, id, hit.rank, hit.matchesForm, card.readings(for: q).count)
        }
        try await missingPassages(db)
        print("Tempi in ms, mediana e p96 di 25 prove per termine")
        for q in ["a", "e", "s", "puellae", "amavissent", "bellum", "città", ""] {
            var times = [Double]()
            for _ in 0..<25 {
                let t = ProcessInfo.processInfo.systemUptime
                _ = try await engine.search(q, direction: .both, limit: 41)
                times.append((ProcessInfo.processInfo.systemUptime - t) * 1000)
            }
            times.sort()
            print("ms", q, times[12], times[23])
        }
    }

    static func missingPassages(_ db: URL) async throws {
        let files = FileManager.default
        let folder = files.temporaryDirectory.appendingPathComponent(UUID().uuidString, isDirectory: true)
        try files.createDirectory(at: folder, withIntermediateDirectories: false)
        defer { try? files.removeItem(at: folder) }
        let url = folder.appendingPathComponent("isolato.sqlite")
        try files.copyItem(at: db, to: url)
        let isolated = Lexicon(url: url)
        print("senza tsv", try await isolated.search("puella", direction: .both).map(\.id))
        for id in ["puella", "sum", "amo"] {
            let detail = try await isolated.detail(id)
            precondition(detail.card?.grammar.isEmpty == false && detail.passageUnavailable && detail.passage == nil)
            print("scheda caricata senza passi", id)
        }
    }
}
