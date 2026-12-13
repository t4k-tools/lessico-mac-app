import Foundation
@main struct Probe {
 static func main() async throws {
  let db=URL(fileURLWithPath:"dati/dizionario.sqlite")
  let app=Lexicon(url:db)
  for (dir,queries) in [(Direction.italian,["nessuno","bicchiere","acero","questore","questeur","là","la","si","sì","se","sé","fatto","dà","da","essere in grado di","essere  in grado di","città","e","è","po'","un po'"]), (.latin,["ait","fac","fer","dic","duc","non  vult","non vult","non\u{a0}vult","sese","affero","senatusque","dicentem","qui","mālum","malum"])] {
    for s in queries{
      let hits=try await app.search(s,direction:dir,limit:4)
      print(s,hits.map{$0.id+"("+String($0.rank)+")"}.joined(separator:","))
    }
  }
  // Il test sui passi danneggiati usa esclusivamente una directory effimera di proprietà della prova.
  let dir=FileManager.default.temporaryDirectory.appendingPathComponent(UUID().uuidString)
  try FileManager.default.createDirectory(at:dir,withIntermediateDirectories:false)
  defer { try? FileManager.default.removeItem(at:dir) }
  let copy=dir.appendingPathComponent("dizionario.sqlite")
  let path=dir.appendingPathComponent("passi.tsv")
  try FileManager.default.copyItem(at:db,to:copy)
  let original=try String(contentsOfFile:"fonti/perseus/passi.tsv",encoding:.utf8)
  let duplicate=String(original.split(separator:"\n").first { $0.hasPrefix("fero\t") }!)
      .replacingOccurrences(of:"numerus",with:"ALTERATO") + "\n"
  for line in [duplicate,"errore\n","fero\tn0\tX\tX\tX\tX\tX\n"]{
   try (original+line).write(to:path,atomically:true,encoding:.utf8)
   let temp=Lexicon(url:copy)
   for id in ["fero","careo","nemo"]{
    let d=try await temp.detail(id)
    let baseline=try await app.detail(id)
    precondition(!d.passageUnavailable && d.passagesPartial && d.passage?.latin==baseline.passage?.latin)
    print(id,d.passageUnavailable,d.passage?.latin.prefix(24) ?? "-",d.card?.examples.count ?? 0)
   }
  }
 }
}
