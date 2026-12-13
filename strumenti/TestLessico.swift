import Foundation

@main
struct TestLessico {
    static func main() async throws {
        let url = URL(fileURLWithPath:CommandLine.arguments.dropFirst().first ?? "dati/dizionario.sqlite")
        let engine = Lexicon(url:url)
        let cases: [(String, Direction, String)] = [
            ("amāvī",.latin,"amo"), ("tuli",.both,"fero"), ("ROSAE",.both,"rosa"),
            ("puellae",.latin,"puella"), ("amavissent",.latin,"amo"), ("urbibus",.latin,"urbs"),
            ("regis",.latin,"rex"), ("fuerunt",.latin,"sum"), ("legere",.latin,"lego"),
            ("citta",.italian,"urbs"), ("VIRTÙ",.italian,"virtus"), ("guerra",.italian,"bellum"),
            ("casa",.italian,"domus"), ("casa",.latin,"casa"), ("libro",.italian,"liber2"),
            ("morte",.italian,"mors"), ("volare",.italian,"volo2"), ("furto",.italian,"furtum"),
            ("jus",.latin,"jus"), ("  VĪDEO ",.latin,"video"), ("amare",.both,"amo"),
            ("portare",.italian,"porto"), ("portare",.italian,"fero"),
            ("victis",.latin,"vinco"), ("puellae.",.latin,"puella"), ("quante volte",.italian,"quotiens"),
            ("inquit",.latin,"inquam"), ("mecum",.latin,"ego"), ("memineram",.latin,"memini"),
            ("oderam",.latin,"odi"), ("amabat",.latin,"amo"), ("lege",.latin,"lego"),
            ("bibliothecae",.latin,"bibliotheca"), ("alleanza",.italian,"foedus2"),
            ("intra",.latin,"intra"), ("intra",.latin,"intro"), ("interfuit",.latin,"intersum"),
            ("introierunt",.latin,"introeo"), ("acero",.italian,"acer2"), ("ambabus",.latin,"ambo"),
            ("quingenta",.latin,"quingenti"), ("entro",.italian,"intra"), ("iussu",.latin,"jussus"),
            ("nove",.italian,"novem"), ("tempo",.italian,"tempus"), ("tempo",.italian,"tempestas")
        ]
        for (text, mode, id) in cases {
            let entries = try await engine.search(text,direction:mode)
            precondition(entries.prefix(5).contains{$0.id==id},text+" manca "+id)
        }
        let dual=try await engine.search("amare",direction:.both)
        let italianOnly=try await engine.search("amare",direction:.italian)
        precondition(dual.first?.id=="amo" && dual.first?.matchesForm==true)
        precondition(italianOnly.first?.id=="amo" && italianOnly.first?.matchesForm==false)
        let amo=try await engine.detail("amo")
        precondition(amo.card?.readings(for:"amare")==["Infinito presente"])
        let walls=try await engine.detail("moenia")
        precondition(walls.card?.readings(for:"—").isEmpty==true)
        let homonyms = try await engine.search("liber",direction:.both)
        precondition(Set(homonyms.prefix(2).map(\.id))==["liber","liber2"])
        for term in ["%","_","x' OR 1=1","zzzxxx"] {
            let rows=try await engine.search(term,direction:.both)
            precondition(rows.isEmpty)
        }
        let roses = try await engine.detail("rosa")
        precondition(roses.card?.readings(for:"rosae").count==4)
        precondition(roses.cases.count==6)
        let relative=try await engine.detail("qui2")
        precondition(relative.card?.readings(for:"quem")==["Maschile · Accusativo singolare"])
        let city=try await engine.detail("in")
        precondition(city.card?.examples.contains{$0.latin.contains("in urbem")}==true)
        let fero = try await engine.detail("fero")
        precondition(fero.card?.readings(for:"tuli")==["Indicativo perfetto · 1ª persona singolare"])
        for (text,id,count) in [("puella","puella",3),("puellae.","puella",4),("bellum","bellum",3),
                              ("rex,","rex",2),("se","se",4),("victis","vinco",1),("fuerant","sum",1),
                              ("domi","domus",1),("amabat","amo",1),("mecum","ego",1),("inquit","inquam",1)] {
            let hits=try await engine.search(text,direction:.latin)
            let hit=hits.first{$0.id==id}!
            let detail=try await engine.detail(id)
            precondition(hit.matchesForm && detail.card!.readings(for:hit.query).count==count,text)
            if text=="victis" { precondition(!hits.contains{$0.id=="victus"}) }
        }
        for (text,id) in [("ācer","acer"),("ăcer","acer2"),("mālum","malum2"),("mălum","malum"),("dĭco","dico"),("ŏs","os")] {
            let hits=try await engine.search(text,direction:.latin)
            precondition(hits.first?.id==id,text)
        }
        for (text,id) in [("è","sum"),("sono","sum"),("ho","habeo"),("poiche","quoniam"),
                          ("poiché","quoniam"),("percio","ideo"),("diversita","diversitas")] {
            let hits=try await engine.search(text,direction:.italian)
            precondition(hits.first?.id==id && !hits[0].matchesForm,text)
        }
        for (text,id) in [("si","se"),("sì","ita"),("se","si"),("sé","se"),("questore","quaestor"),
                          ("essere  in grado di","possum"),("«un po’»","aliquantum"),("po'","aliquantum")] {
            let hits=try await engine.search(text,direction:.italian)
            precondition(hits.first?.id==id,text)
        }
        for (text,id) in [("fac","facio"),("fer","fero"),("ait","aio"),("aiunt","aio"),("sese","se"),
                          ("non\u{a0}vult","nolo"),("affero","adfero"),("dicentem","dico2"),("senatusque","senatus")] {
            let hits=try await engine.search(text,direction:.latin)
            let detail=try await engine.detail(id)
            precondition(hits.first?.id==id && !detail.card!.readings(for:searchText(text)).isEmpty,text)
        }
        let expanded: [(String,String,String)] = [
            ("sedentem","sedeo","accusativo singolare"),("morituri","morior","Participio futuro"),
            ("locuti","loquor","di un deponente"),("afferri","adfero","Infinito presente passivo"),
            ("fertur","fero","Indicativo presente passivo"),("attulisset","adfero","Congiuntivo piuccheperfetto"),
            ("euntium","eo","genitivo plurale"),("abessent","absum","Congiuntivo imperfetto"),
            ("abisse","abeo","Infinito perfetto"),("nosse","nosco","forma contratta"),
            ("proficiscere","proficiscor","Imperativo presente deponente"),("fiet","fio","Indicativo futuro"),
            ("ambulavimus","ambulo","Indicativo perfetto"),("praestitit","praesto","Indicativo perfetto")
        ]
        for (text,id,reading) in expanded {
            let hits=try await engine.search(text,direction:.latin)
            let detail=try await engine.detail(id)
            precondition(hits.contains{$0.id==id && $0.matchesForm},text)
            precondition(detail.card!.readings(for:text).contains{$0.contains(reading)},text)
        }
        let read = try await engine.detail("lego")
        precondition(read.card!.readings(for:"legendum").count==2)
        let loves = try await engine.detail("amans")
        precondition(loves.card?.passageAlternatives==["amo"])
        let ambiguities = try await engine.search("amanti",direction:.latin)
        precondition(Set(ambiguities.map(\.id)).isSuperset(of:["amo","amans"]))
        print("OK",expanded.count,"forme verbali, letture multiple e avviso nei rinvii.")
        for title in ["acero","bicchiere","si","sì","se","sé","questore","città","è"] {
            let words=try await engine.italianTitles(title=="città" ? "citta" : title)
            let page=try await engine.italian(title,byTitle:true)
            precondition(words==[title] && page.articles.first?.word==title,title)
        }
        for (word,cat) in [("si","pronome"),("se","congiunzione"),("essere","verbo"),("potere","verbo")] {
            let lookup=try await engine.italian(word)
            let senses=lookup.articles[0].orderedSenses(for:cat)
            precondition(senses.first?.label.lowercased()==cat,word)
            if word=="si" || word=="se" { precondition(senses.last?.origin != nil && senses.last?.url != nil) }
        }
        let prefix=try await engine.search("puell",direction:.latin)
        precondition(prefix.allSatisfy{!$0.matchesForm})
        let nemo = try await engine.italian("nessuno")
        precondition(nemo.direct && nemo.articles.count==1)
        let article=nemo.articles[0]
        precondition(article.word=="nessuno" && article.origin.contains("ne ipse unus"))
        precondition(article.senses.count>=4 && article.notes.contains{$0.contains("Neminem video")})
        for word in ["portare","sopportare","voler bene","città","libro"] {
            let item=try await engine.italian(word)
            precondition(item.direct && item.articles.first?.word==word,word)
        }
        let missing=try await engine.italian("zzzz' OR 1=1 --")
        precondition(!missing.direct && missing.articles.isEmpty)
        let phrase=try await engine.italian("essere in grado di")
        precondition(!phrase.direct && phrase.articles.contains{$0.word=="grado"})
        var library = Library()
        library.toggle("liber2")
        library.toggle("liber")
        library.toggle("liber")
        for i in 0...65 { library.visit(String(i)) }
        library.visit("64")
        precondition(library.history.count==60 && library.history.first=="64" && Set(library.history).count==60)
        let copy = try JSONDecoder().decode(Library.self,from:JSONEncoder().encode(library))
        precondition(copy == library && copy.favorites==["liber2"])
        library.clear()
        precondition(library.history.isEmpty && library.favorites==["liber2"])
        let saved=try await engine.entries(["liber2","amo","liber"])
        precondition(saved.map(\.id)==["liber2","amo","liber"])
        let all=try await engine.search("",direction:.both,limit:Int.max)
        let total=try await engine.lemmaCount()
        precondition(total>=10000 && Set(all.map{normalized($0.lemma)}).count==total)
        var cards=0
        for e in all {
            let detail=try await engine.detail(e.id)
            if let card=detail.card {
                cards+=1
                precondition(!card.grammar.isEmpty && card.grammar.allSatisfy {
                    !$0.rule.isEmpty && !$0.title.isEmpty && !$0.source.isEmpty &&
                    URL(string:$0.url)?.scheme=="https" && $0.latin.isEmpty==$0.italian.isEmpty
                }, e.id+" senza regola o riferimento")
                if e.id=="ut" { precondition(card.grammar.contains { $0.title=="Finale o consecutiva?" }) }
                if e.id=="cum2" { precondition(card.grammar.first?.title=="Cum narrativo") }
                if e.id=="cum" { precondition(card.grammar.first?.source.hasSuffix("413")==true) }
                precondition(!card.guide.isEmpty && (detail.passage != nil || !card.examples.isEmpty),e.id)
                precondition(!card.examples.isEmpty || !detail.glosses.isEmpty, e.id+" senza aiuto in italiano")
                if e.id=="fero" {
                    precondition(!detail.glosses.isEmpty && card.examples.contains{$0.focus=="tuli"})
                }
                let indexed=Set((detail.forms+[e.lemma]).map{normalized($0)})
                precondition(!detail.passageUnavailable && !detail.passagesPartial)
                for word in detail.forms {
                    precondition(!card.readings(for:word).isEmpty,e.id+" senza analisi per "+word)
                }
                for table in card.sections {
                    for row in table.rows {
                        for word in [row.singular,row.plural] where word != "—" {
                            precondition(indexed.contains(normalized(word)),e.id+" "+word)
                        }
                    }
                }
            }
        }
        precondition(cards==all.count)
        print("OK",cases.count,"ricerche,",all.count,"voci,",cards,"schede. Preferiti e cronologia verificati.")
    }
}
