import Foundation

// Misura il motore nativo e la lettura delle forme, senza il disegno della finestra.
@main struct Tempi {
    static func main() async throws {
        let path = CommandLine.arguments.dropFirst().first ?? "Lessico.app/Contents/Resources/dizionario.sqlite"
        let engine = Lexicon(url: URL(fileURLWithPath:path))
        for word in ["a","pu","sedentem","se","morituri","legendum","attulisset","afferri",
                     "proficiscere","amanti","amaverit","fertur","absum","aiebat","sese","audierat"] {
            guard let hit = try await engine.search(word,direction:.latin).first else {
                preconditionFailure(word)
            }
            _ = try await engine.detail(hit.id)
        }
        let entries = try await engine.search("",direction:.both,limit:10000)
        let clock = ContinuousClock()
        let start = clock.now
        var cards = 0, forms = 0
        for i in stride(from:0,to:entries.count,by:50) {
            let detail = try await engine.detail(entries[i].id)
            guard let card = detail.card else { preconditionFailure(entries[i].id) }
            cards += 1
            for word in detail.forms {
                precondition(!card.readings(for:word).isEmpty,word)
                forms += 1
            }
        }
        print(cards,"schede,",forms,"forme in",start.duration(to:clock.now))
    }
}
