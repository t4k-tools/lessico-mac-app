import SwiftUI
import CoreText

// Esplicita il property wrapper anche sui Command Line Tools privi di SwiftUIMacros.
private typealias ViewState<T> = SwiftUI.State<T>

@main
struct LessicoApp: App {
    // Tutte le finestre condividono la stessa cronologia e gli stessi segnalibri.
    @ViewState private var library = Library.restore()
    var body: some Scene {
        WindowGroup {
            DictionaryView(library:$library)
            #if os(macOS)
                .frame(minWidth: 390, idealWidth: 540, minHeight: 540, idealHeight: 790)
            #endif
        }.onChange(of:library) { _, value in value.save() }
    }
}

private struct Palette {
    let scheme: ColorScheme
    var paper: Color { scheme == .dark ? Color(white:0.075) : .white }
    var ink: Color { scheme == .dark ? Color(white:0.93) : Color(white:0.13) }
    var link: Color { scheme == .dark ? Color(red:0.55,green:0.67,blue:0.95) : Color(red:0.2,green:0.4,blue:0.8) }
    var dim: Color { scheme == .dark ? Color(white:0.79) : Color(white:0.34) }
    var line: Color { scheme == .dark ? Color(white:0.45) : Color(white:0.65) }
    var cell: Color { scheme == .dark ? Color(white:0.13) : Color(white:0.975) }
    var header: Color { scheme == .dark ? Color(white:0.17) : Color(white:0.92) }
}

// Vector sceglie il primo carattere della famiglia disponibile sul dispositivo.
private enum Wiki {
    private static let serif: String = {
        let families = CTFontManagerCopyAvailableFontFamilyNames() as? [String] ?? []
        return ["Linux Libertine","Georgia","Times","Source Serif 4"].first(where:families.contains) ?? "Times New Roman"
    }()
    static let title = Font.custom(serif,size:29,relativeTo:.largeTitle)
    static let section = Font.custom(serif,size:24,relativeTo:.title2)
    static let body = Font.custom("Helvetica",size:16,relativeTo:.body)
    static let small = Font.custom("Helvetica",size:14,relativeTo:.subheadline)
}

private enum Appearance: String {
    case system, light, dark
    static let key = "lessico.appearance.1"

    var scheme: ColorScheme? {
        switch self {
        case .system: return nil
        case .light: return .light
        case .dark: return .dark
        }
    }
}

private struct LightButton: View {
    @Environment(\.colorScheme) private var scheme
    @AppStorage(Appearance.key) private var appearance: Appearance = .system
    private var isDark: Bool { scheme == .dark }
    private var action: String { isDark ? "Passa alla modalità chiara" : "Passa alla modalità scura" }

    var body: some View {
        Button {
            appearance = isDark ? .light : .dark
        } label: {
            Image(systemName:isDark ? "lightbulb" : "lightbulb.fill")
                .font(.system(size:20))
                .foregroundStyle(isDark ? Color(red:1,green:0.84,blue:0.44) : Color(red:0.65,green:0.39,blue:0.025))
                .frame(width:44,height:44).contentShape(Rectangle())
        }.buttonStyle(.plain)
            .help(action)
            .accessibilityLabel(action)
            .accessibilityValue(isDark ? "Modalità scura" : "Modalità chiara")
            .contextMenu {
                Button("Segui il sistema") { appearance = .system }
            }
    }
}

private enum Page: String, Hashable { case search = "Lessico", saved = "Preferiti", recent = "Cronologia" }

private struct Request: Equatable {
    let page: Page
    let query: String
    let direction: Direction
    let ids: [String]
    let limit: Int
}

struct DictionaryView: View {
    @Environment(\.colorScheme) private var scheme
    @AppStorage(Appearance.key) private var appearance: Appearance = .system
    @Binding var library: Library
    @ViewState private var lemmaCount = ""
    @ViewState private var page: Page = .search
    @ViewState private var query = ""
    @ViewState private var direction: Direction = .both
    @ViewState private var results: [Entry] = []
    @ViewState private var completed: Request?
    @ViewState private var failed = false
    @ViewState private var italianTitles: [String] = []
    @ViewState private var selectedTitle: Translation?
    @ViewState private var showInfo = false
    @ViewState private var showClear = false
    @ViewState private var limit = 40
    @FocusState private var editing: Bool
    private var colors: Palette { Palette(scheme:scheme) }
    private var request: Request {
        Request(page:page,query:query.trimmingCharacters(in:.whitespacesAndNewlines),direction:direction,
                ids:page == .saved ? library.favorites : page == .recent ? library.history : [],limit:limit)
    }
    private var prompt: String {
        switch direction {
        case .both: return "Latino o italiano"
        case .italian: return "Parola italiana"
        case .latin: return "Lemma o forma latina"
        }
    }
    private func tab(_ next: Page, _ symbol: String) -> some View {
        Button {
            editing = false
            page = next == page ? .search : next
        } label: {
            Image(systemName: symbol).frame(width:44,height:44)
                .background(page == next ? colors.ink.opacity(0.13) : Color.clear,in:Circle())
        }.accessibilityLabel(page == next ? "Torna alla ricerca" : next.rawValue)
    }

    var body: some View {
        NavigationStack {
            VStack(spacing:0) {
                HStack(spacing:0) {
                    Text(page.rawValue).font(Wiki.title)
                        .foregroundStyle(colors.ink).minimumScaleFactor(0.65).lineLimit(1)
                        .accessibilityAddTraits(.isHeader)
                    Spacer(minLength:2)
                    LightButton()
                    tab(.recent,"clock")
                    tab(.saved,page == .saved ? "bookmark.fill" : "bookmark")
                    Button { showInfo=true } label: {
                        Image(systemName:"info.circle").frame(width:44,height:44)
                    }.accessibilityLabel("Informazioni e licenza")
                }.font(.title3).padding(.vertical,8).padding(.horizontal,16)
                if page == .search { searchBar }
                else {
                    Button { page = .search } label: {
                        Label("Torna alla ricerca",systemImage:"arrow.left").frame(maxWidth:.infinity,alignment:.leading).frame(minHeight:44)
                    }.padding(.horizontal,18)
                }
                Divider()
                resultsView
            }
            .frame(maxWidth:740)
            .frame(maxWidth:.infinity)
            .background(colors.paper.ignoresSafeArea())
            .buttonStyle(.plain)
            .navigationDestination(for:Entry.self) { entry in
                DetailView(entry:entry,library:$library)
            }
        }
        .tint(colors.link)
        .task {
            if let count = try? await Lexicon.shared.lemmaCount() {
                lemmaCount=count.formatted(.number.locale(Locale(identifier:"it_IT"))) + " lemmi"
            }
        }
        .onChange(of:query) { _,_ in limit=40 }
        .onChange(of:direction) { _,_ in limit=40 }
        .task(id:request) { [request] in await load(request) }
        .sheet(item:$selectedTitle) { item in
            ItalianSheet(translation:item,lemma:"").preferredColorScheme(appearance.scheme)
        }
        .sheet(isPresented:$showInfo) { Information(lemmaCount:lemmaCount).preferredColorScheme(appearance.scheme) }
        .preferredColorScheme(appearance.scheme)
        .confirmationDialog("Cancellare le voci recenti?",isPresented:$showClear,titleVisibility:.visible) {
            Button("Cancella cronologia",role:.destructive) { library.clear() }
            Button("Annulla",role:.cancel) {}
        }
    }

    private var searchBar: some View {
        VStack(spacing:12) {
            HStack(spacing:10) {
                Image(systemName:"magnifyingglass").foregroundStyle(colors.ink)
                TextField(prompt,text:$query)
                    .textFieldStyle(.plain).focused($editing)
                    .autocorrectionDisabled().onSubmit { editing=false }
                    #if os(iOS)
                    .textInputAutocapitalization(.never).submitLabel(.search)
                    #endif
                if !query.isEmpty {
                    Button { query=""; editing=true } label: {
                        Image(systemName:"xmark.circle.fill").foregroundStyle(.secondary).frame(width:44,height:44)
                    }.accessibilityLabel("Cancella testo")
                }
            }.font(Wiki.body).frame(minHeight:46).padding(.leading,15)
                .background(.background,in:RoundedRectangle(cornerRadius:2))
                .overlay(RoundedRectangle(cornerRadius:2).stroke(colors.ink.opacity(editing ? 0.85 : 0.42)))
            ViewThatFits(in:.horizontal) {
                HStack(spacing:16) {
                    ForEach(Direction.allCases) { d in
                        Button { direction=d } label: {
                            Text(d.rawValue).font(Wiki.small).fixedSize()
                                .frame(minHeight:44)
                                .foregroundStyle(direction==d ? colors.ink : colors.link)
                                .overlay(alignment:.bottom) {
                                    if direction==d { colors.ink.frame(height:2) }
                                }
                        }.accessibilityAddTraits(direction==d ? .isSelected : [])
                    }
                }
                Picker("Direzione",selection:$direction) {
                    ForEach(Direction.allCases) { d in Text(d.rawValue).tag(d) }
                }.pickerStyle(.menu)
            }.frame(maxWidth:.infinity,alignment:.leading)
        }.padding(.horizontal,16)
    }

    private var resultsView: some View {
        ScrollView {
            LazyVStack(alignment:.leading,spacing:0) {
                if page == .search && query.trimmingCharacters(in:.whitespacesAndNewlines).isEmpty {
                    ScrollView(.horizontal,showsIndicators:false) {
                        HStack(spacing:8) {
                            ForEach(direction == .italian ? ["amare","città","tempo","casa"] : ["puellae","tuli","utor","in","rosae"],id:\.self) { example in
                                Button { query=example; editing=false } label: {
                                    Text(example).font(Wiki.small).foregroundStyle(colors.link)
                                        .padding(.horizontal,5).frame(minWidth:44,minHeight:44)
                                }
                            }
                        }
                    }.padding(.top,16)
                }
                if completed == request && !italianTitles.isEmpty {
                    Text("Vocabolario italiano").font(Wiki.section).padding(.top,12).accessibilityAddTraits(.isHeader)
                    ForEach(italianTitles,id:\.self) { title in
                        Button { editing=false; selectedTitle=Translation(text:title) } label: {
                            Label(title,systemImage:"book").frame(maxWidth:.infinity,minHeight:44,alignment:.leading)
                                .contentShape(Rectangle())
                        }.buttonStyle(.plain).foregroundStyle(colors.link)
                    }
                    Divider()
                }
                if completed?.page != page || completed?.query != request.query || completed?.direction != direction {
                    ProgressView().controlSize(.small).frame(maxWidth:.infinity).padding()
                } else if failed {
                    ContentUnavailableView("Archivio non disponibile",systemImage:"exclamationmark.triangle",description:Text("Controlla che l’app contenga il database Lessico."))
                } else if results.isEmpty && !italianTitles.isEmpty {
                    Text("Nessuna traduzione latina indicizzata.").font(Wiki.small).foregroundStyle(colors.dim)
                } else if results.isEmpty {
                    emptyState
                } else {
                    HStack {
                        Text(page == .search ? (request.query.isEmpty ? "Parole frequenti" : (italianTitles.isEmpty ? "Risultati" : "Voci latine")) : (page == .saved ? "Voci salvate" : "Voci recenti"))
                            .font(Wiki.section).foregroundStyle(colors.ink).accessibilityAddTraits(.isHeader)
                        Spacer()
                        if page == .recent {
                            Button("Cancella") { showClear=true }.foregroundStyle(colors.link).frame(minHeight:44)
                        } else if page == .search && request.query.isEmpty {
                            Text(lemmaCount).font(Wiki.small).foregroundStyle(colors.dim)
                        }
                    }.padding(.vertical,12)
                    ForEach(Array(results.prefix(page == .search ? limit : results.count))) { item in
                        Divider()
                        HStack(spacing:6) {
                            NavigationLink(value:item) {
                                VStack(alignment:.leading,spacing:5) {
                                    if let label=item.sourceLabel {
                                        Text(label).font(.caption.weight(.medium)).foregroundStyle(colors.link)
                                    }
                                    ViewThatFits(in:.horizontal) {
                                        HStack(alignment:.firstTextBaseline,spacing:9) { heading(item) }
                                        VStack(alignment:.leading,spacing:3) { heading(item) }
                                    }
                                    Text(item.gloss).font(Wiki.body).lineSpacing(4).lineLimit(3).multilineTextAlignment(.leading)
                                }.frame(maxWidth:.infinity,alignment:.leading)
                                .padding(.vertical,13).contentShape(Rectangle())
                            }.accessibilityElement(children:.combine)
                            Bookmark(entry:item,library:$library)
                        }
                    }
                    if page == .search && results.count>limit {
                        Button("Mostra altre voci") { limit+=40 }
                            .frame(maxWidth:.infinity,minHeight:52).foregroundStyle(colors.link)
                    }
                }
            }.padding(.horizontal,19).padding(.bottom,30)
        }
        .scrollDismissesKeyboard(.interactively)
        .id(page == .search ? query+direction.rawValue : page.rawValue)
    }
    @ViewBuilder private func heading(_ item: Entry) -> some View {
        Text(item.lemma).font(Wiki.section).foregroundStyle(colors.ink)
        Text(item.category).font(Wiki.small).italic().foregroundStyle(colors.dim)
    }
    @ViewBuilder private var emptyState: some View {
        switch page {
        case .saved: ContentUnavailableView("Nessun preferito",systemImage:"bookmark",description:Text("Tocca il segnalibro di una voce per ritrovarla qui."))
        case .recent: ContentUnavailableView("Cronologia vuota",systemImage:"clock",description:Text("Qui troverai le ultime 60 voci aperte."))
        case .search: ContentUnavailableView("Nessun risultato",systemImage:"text.magnifyingglass",description:Text("Prova il lemma o le sue prime lettere. Le forme flesse sono disponibili solo in parte."))
        }
    }
    @MainActor private func load(_ r: Request) async {
        do {
            let items: [Entry]
            var titles: [String] = []
            if r.page == .search {
                try Task.checkCancellation()
                if r.direction != .latin { titles=try await Lexicon.shared.italianTitles(r.query) }
                items=try await Lexicon.shared.search(r.query,direction:r.direction,limit:r.limit+1)
            } else {
                items=try await Lexicon.shared.entries(r.ids)
            }
            try Task.checkCancellation()
            italianTitles=titles
            results=items
            failed=false
            completed=r
        } catch {
            if !Task.isCancelled { failed=true; completed=r; results=[]; italianTitles=[] }
        }
    }
}

private struct Bookmark: View {
    let entry: Entry
    @Binding var library: Library
    private var saved: Bool { library.favorites.contains(entry.id) }
    var body: some View {
        Button { library.toggle(entry.id) } label: {
            Image(systemName:saved ? "bookmark.fill" : "bookmark")
                .font(.title3).frame(width:44,height:44)
        }.buttonStyle(.plain)
        .accessibilityLabel((saved ? "Rimuovi dai preferiti " : "Salva nei preferiti ")+entry.lemma+" · "+entry.gloss)
    }
}

// Una sola area di attivazione, separata dai link e dalle tabelle del contenuto.
private struct ExpandableSection<Content: View>: View {
    private let title: String
    private let content: () -> Content
    @ViewState private var expanded = false
    @Environment(\.colorScheme) private var scheme

    init(_ title: String, @ViewBuilder content: @escaping () -> Content) {
        self.title = title
        self.content = content
    }

    var body: some View {
        VStack(alignment: .leading, spacing: 0) {
            Button {
                expanded.toggle()
            } label: {
                HStack(spacing: 8) {
                    Image(systemName: expanded ? "chevron.down" : "chevron.right")
                        .font(.system(size: 14, weight: .semibold))
                        .frame(width: 20)
                        .accessibilityHidden(true)
                    Text(title).font(Wiki.body.bold())
                        .multilineTextAlignment(.leading)
                        .fixedSize(horizontal: false, vertical: true)
                }
                .foregroundStyle(Palette(scheme: scheme).link)
                .padding(.vertical, 8)
                .frame(maxWidth: .infinity, minHeight: 48, alignment: .leading)
                .contentShape(Rectangle())
            }
            .buttonStyle(.plain)
            .accessibilityValue(expanded ? "Aperta" : "Chiusa")
            if expanded { content() }
        }
    }
}

private struct Translation: Identifiable {
    let text: String
    var id: String { text }
}

private struct ItalianSheet: View {
    let translation: Translation
    let lemma: String
    var category: String = ""
    @Environment(\.dismiss) private var dismiss
    @Environment(\.colorScheme) private var scheme
    @ViewState private var lookup: ItalianLookup?
    @ViewState private var failed=false
    private var colors: Palette { Palette(scheme:scheme) }

    var body: some View {
        VStack(spacing:0) {
            HStack {
                Text("Dizionario italiano").font(Wiki.small).foregroundStyle(colors.dim)
                Spacer()
                Button("Chiudi") { dismiss() }
                    .keyboardShortcut(.cancelAction).buttonStyle(.plain)
                    .foregroundStyle(colors.link).frame(minHeight:44)
            }.padding(.horizontal,18)
            Divider()
            ScrollView {
                VStack(alignment:.leading,spacing:14) {
                    Text(lemma.isEmpty ? "Voce italiana" : lemma+" → "+translation.text).font(Wiki.small).foregroundStyle(colors.dim)
                    if let lookup {
                        if !lookup.direct {
                            Text(lookup.articles.isEmpty
                                ? "La voce completa non è disponibile offline."
                                : "Per questa espressione sono disponibili le singole parole.")
                            if let encoded=translation.text.addingPercentEncoding(withAllowedCharacters:.alphanumerics),
                               let url=URL(string:"https://www.treccani.it/vocabolario/ricerca/"+encoded+"/") {
                                Link("Cerca «"+translation.text+"» su Treccani ↗",destination:url)
                            }
                        }
                        ForEach(lookup.articles,id:\.word) { article in
                            ItalianDefinition(article:article,category:lookup.direct ? category : "")
                        }
                    } else if failed {
                        Text("Impossibile leggere il dizionario italiano.")
                    } else { ProgressView() }
                }.frame(maxWidth:.infinity,alignment:.leading).padding(18)
                    .font(Wiki.body).lineSpacing(4).textSelection(.enabled)
            }
        }.foregroundStyle(colors.ink).background(colors.paper).tint(colors.link)
        #if os(macOS)
        .frame(minWidth:360,idealWidth:520,minHeight:380,idealHeight:600)
        #endif
        .task(id:translation.id) {
            do {
                let result=try await Lexicon.shared.italian(translation.text,byTitle:lemma.isEmpty)
                try Task.checkCancellation()
                lookup=result
            } catch { if !Task.isCancelled { failed=true } }
        }
    }
}

private struct ItalianDefinition: View {
    let article: ItalianArticle
    let category: String
    @Environment(\.colorScheme) private var scheme
    private var colors: Palette { Palette(scheme:scheme) }
    var body: some View {
        VStack(alignment:.leading,spacing:12) {
            Text(article.word).font(Wiki.title).accessibilityAddTraits(.isHeader)
            Divider()
            Text("Etimologia").font(Wiki.section).accessibilityAddTraits(.isHeader)
            Text(article.origin.isEmpty ? "Etimologia non disponibile nella fonte." : article.origin)
            if let source=article.originURL {
                Link("Origine · Wikizionario ↗",destination:source).font(Wiki.small)
                if !article.wiki {
                    Link("Etimologia adattata · CC BY-SA 4.0 ↗",destination:URL(string:"https://creativecommons.org/licenses/by-sa/4.0/")!).font(Wiki.small)
                }
            }
            Text("Significati").font(Wiki.section).accessibilityAddTraits(.isHeader)
            ForEach(Array(article.orderedSenses(for:category).enumerated()),id:\.offset) { i,sense in
                VStack(alignment:.leading,spacing:4) {
                    Text("\(i+1). "+sense.label).bold()
                    Text(sense.text)
                    if let origin=sense.origin { Text(origin).foregroundStyle(colors.dim) }
                    if let url=sense.url { Link("Treccani · "+sense.label+" ↗",destination:url) }
                    if !sense.example.isEmpty {
                        Text(sense.example).italic().padding(.leading,12)
                            .overlay(alignment:.leading) { colors.line.frame(width:3) }
                    }
                }
            }
            if !article.notes.isEmpty {
                Text("Uso e traduzione").font(Wiki.section).accessibilityAddTraits(.isHeader)
                ForEach(article.notes,id:\.self) { Text($0) }
            }
            Divider()
            VStack(alignment:.leading,spacing:8) {
                if article.wiki {
                    Text("Testo adattato dai contributori del Wikizionario italiano. Accezioni e origine possono riferirsi anche ad altri usi della parola.")
                    Link("Wikizionario · "+article.word+" ↗",destination:article.url)
                    Link("CC BY-SA 4.0 ↗",destination:URL(string:"https://creativecommons.org/licenses/by-sa/4.0/")!)
                } else {
                    Text("Scheda redatta per Lessico. Approfondimenti online")
                    if article.word == "nessuno" {
                        Link("Il Nuovo De Mauro ↗",destination:article.url)
                        Link("Vocabolario Treccani ↗",destination:URL(string:"https://www.treccani.it/vocabolario/nessuno/")!)
                    } else {
                        Link("Vocabolario Treccani ↗",destination:article.url)
                    }
                }
            }.font(Wiki.small).foregroundStyle(colors.dim)
        }
    }
}

private struct DetailView: View {
    @ViewState private var translation: Translation?
    private var translationButtons: some View {
        ForEach(Array(entry.gloss.components(separatedBy:", ").enumerated()),id:\.offset) { _, text in
            Button { translation=Translation(text:text) } label: {
                Text(text).underline().foregroundStyle(colors.link)
                    .multilineTextAlignment(.leading).frame(minWidth:44,minHeight:44,alignment:.leading)
                    .contentShape(Rectangle())
            }.buttonStyle(.plain).accessibilityLabel("Dizionario italiano, "+text)
        }
    }

    let entry: Entry
    @Binding var library: Library
    @Environment(\.colorScheme) private var scheme
    @ViewState private var detail: Detail?
    @ViewState private var detailFailed = false
    private var colors: Palette { Palette(scheme:scheme) }
    private var matched: String { entry.matchesForm ? normalized(entry.query) : "" }
    var body: some View {
        ScrollView {
            VStack(alignment:.leading,spacing:14) {
                VStack(alignment:.leading,spacing:0) {
                    HStack(spacing:0) {
                        Text(entry.category).font(Wiki.small).italic().foregroundStyle(colors.dim)
                        Spacer(minLength:4)
                        LightButton()
                        Bookmark(entry:entry,library:$library)
                    }
                    Text(entry.lemma).font(Wiki.title).foregroundStyle(colors.ink)
                        .accessibilityAddTraits(.isHeader)
                }
                colors.line.frame(height:1)
                ViewThatFits(in:.horizontal) {
                    HStack(spacing:12) { translationButtons }.fixedSize(horizontal:true,vertical:false)
                    VStack(alignment:.leading,spacing:0) { translationButtons }
                }
                if let detail {
                    if let card=detail.card {
                        usage(card)
                        lessons(card.grammar)
                    }
                    if let quote=detail.passage { context(quote,detail) }
                    if detail.passageUnavailable {
                        Text("Passi d’autore non disponibili.").font(Wiki.small).foregroundStyle(colors.dim)
                    } else if detail.passagesPartial {
                        Text("Alcuni passi d’autore non sono disponibili.").font(Wiki.small).foregroundStyle(colors.dim)
                    }
                    Divider()
                    if let card=detail.card { grammar(card) }
                    if !detail.cases.isEmpty {
                        ExpandableSection("I sei casi con esempi") {
                            ForEach(detail.cases,id:\.label) { item in example(item).padding(.top,8) }
                        }
                    }
                    if !detail.forms.isEmpty {
                        ExpandableSection("Forme e varianti indicizzate") {
                            Text(detail.forms.joined(separator:", ")).textSelection(.enabled)
                                .frame(maxWidth:.infinity,alignment:.leading).padding(.top,8)
                        }
                    }
                } else if detailFailed { Text("Dettagli grammaticali non disponibili.") }
                else { ProgressView() }
                Divider()
                Text((entry.local ? "Glossa rielaborata per Lessico." : "Glossa da Collatinus, ripulita automaticamente.")+" Traduzioni e forme in revisione.").font(Wiki.small).foregroundStyle(colors.dim)
            }.font(Wiki.body).foregroundStyle(colors.ink).lineSpacing(4)
                .frame(maxWidth:800,alignment:.leading).padding(16).frame(maxWidth:.infinity)
        }.background(colors.paper.ignoresSafeArea())
        .navigationTitle("Lessico")
        #if os(iOS)
        .navigationBarTitleDisplayMode(.inline)
        #endif
        .sheet(item:$translation) { item in
            ItalianSheet(translation:item,lemma:entry.lemma,category:entry.category).preferredColorScheme(scheme)
        }
        .task(id:entry.id) {
            library.visit(entry.id)
            do {
                let loaded=try await Lexicon.shared.detail(entry.id)
                try Task.checkCancellation()
                detail=loaded
            }
            catch { if !Task.isCancelled { detailFailed=true } }
        }
    }

    private func heading(_ title: String) -> some View {
        VStack(alignment:.leading,spacing:4) {
            Text(title).font(Wiki.section).accessibilityAddTraits(.isHeader)
            colors.line.frame(height:1)
        }
    }

    private func highlight(_ latin: String, _ focus: String) -> Text {
        var line = AttributedString(latin)
        let key = normalized(focus)
        for word in latin.split(whereSeparator:{ !$0.isLetter }) where normalized(String(word))==key {
            if let a=AttributedString.Index(word.startIndex,within:line),
               let b=AttributedString.Index(word.endIndex,within:line) {
                line[a..<b].inlinePresentationIntent = .stronglyEmphasized
            }
        }
        return Text(line).italic()
    }

    private func example(_ item: Card.Example) -> some View {
        VStack(alignment:.leading,spacing:7) {
            Text(item.label).bold()
            highlight(item.latin,item.focus)
            Text(item.italian)
            Text(item.why).font(Wiki.small).foregroundStyle(colors.dim)
        }.fixedSize(horizontal:false,vertical:true)
            .frame(maxWidth:.infinity,alignment:.leading).padding(.leading,16)
            .overlay(alignment:.leading) { colors.line.opacity(0.6).frame(width:3) }
    }

    @ViewBuilder private func usage(_ card: Card) -> some View {
        let readings = matched.isEmpty ? [] : card.readings(for:matched)
        if !readings.isEmpty {
            VStack(alignment:.leading,spacing:5) {
                Text("Possibili letture di "+entry.query).bold().foregroundStyle(colors.ink)
                ForEach(readings,id:\.self) { Text("•  "+$0).padding(.leading,8) }
            }.frame(maxWidth:.infinity,alignment:.leading)
        }
        if readings.isEmpty && entry.matchesForm && normalized(entry.lemma) != matched {
            Text("Forma riconosciuta, analisi parziale.").font(Wiki.small).foregroundStyle(colors.dim)
        }
        VStack(alignment:.leading,spacing:7) {
            heading("Come tradurre")
            Text(card.guide)
            if !card.note.isEmpty && card.note != card.guide { Text(card.note).foregroundStyle(colors.dim) }
        }.fixedSize(horizontal:false,vertical:true)
        let items = card.examples.filter { normalized($0.focus)==matched } + card.examples.filter { normalized($0.focus) != matched }
        if let first=items.first {
            example(first)
            if items.count>1 {
                ExpandableSection(items.count==2 ? "Un altro esempio tradotto" : "Altri esempi tradotti (\(items.count-1))") {
                    ForEach(Array(items.dropFirst()),id:\.latin) { item in example(item).padding(.top,8) }
                }
            }
        }
    }

    private func lessons(_ items: [Card.Lesson]) -> some View {
        let single = items.count == 1
        let caption = single ? "Grammatica · " + items[0].title : "Grammatica · \(items.count) approfondimenti"
        return ExpandableSection(caption) {
            VStack(alignment:.leading,spacing:12) {
                ForEach(items,id:\.title) { item in
                    VStack(alignment:.leading,spacing:7) {
                        if !single {
                            Text(item.title).bold().accessibilityAddTraits(.isHeader)
                        }
                        Text(item.rule).textSelection(.enabled)
                        if !item.latin.isEmpty {
                            VStack(alignment:.leading,spacing:5) {
                                Text(item.latin).italic()
                                Text(item.italian)
                            }.padding(.leading,12).textSelection(.enabled)
                                .overlay(alignment:.leading) { colors.line.opacity(0.65).frame(width:3) }
                        }
                        if let url=URL(string:item.url) {
                            Link(destination:url) {
                                Label(item.source,systemImage:"arrow.up.right.square")
                                    .font(Wiki.small).foregroundStyle(colors.link)
                                    .multilineTextAlignment(.leading).frame(minHeight:44)
                                    .contentShape(Rectangle())
                            }.buttonStyle(.plain).accessibilityHint("Apre la fonte online")
                        }
                    }.frame(maxWidth:.infinity,alignment:.leading)
                    if item.title != items.last?.title { Divider() }
                }
            }.fixedSize(horizontal:false,vertical:true).padding(.top,8)
        }
    }

    private func context(_ quote: Passage, _ detail: Detail) -> some View {
        VStack(alignment:.leading,spacing:9) {
            heading("Nel testo latino")
            highlight(quote.latin,quote.focus)
            Text("\(quote.author) · Lewis & Short, \(quote.head) (\(quote.ref))").font(Wiki.small).foregroundStyle(colors.dim)
            if !quote.direct, let alternatives = detail.card?.passageAlternatives {
                Text("Rinvio automatico da un’altra voce. La forma «\(quote.focus)» può riferirsi anche a «\(alternatives.joined(separator: "», «"))». Verifica il contesto.")
                    .font(Wiki.small).foregroundStyle(colors.dim)
            } else if !quote.direct { Text("Passo da un’altra voce, associato automaticamente per forma.").font(Wiki.small).foregroundStyle(colors.dim) }
            let readings = detail.card?.readings(for:quote.focus) ?? []
            if !readings.isEmpty && normalized(quote.focus) != matched {
                Text(quote.focus+" · "+readings.joined(separator:" / ")).font(Wiki.small).foregroundStyle(colors.dim)
            }
            if !detail.glosses.isEmpty {
                ExpandableSection("Parola per parola") {
                    VStack(alignment:.leading,spacing:8) {
                        Text("Possibili significati delle altre parole riconosciute. Verifica il senso nel contesto.").font(Wiki.small).foregroundStyle(colors.dim)
                        ForEach(Array(detail.glosses.enumerated()),id:\.offset) { _, word in
                            Divider()
                            NavigationLink(value:word) {
                                HStack {
                                    VStack(alignment:.leading,spacing:4) {
                                        Text(word.query+" → "+word.lemma).bold().foregroundStyle(colors.link)
                                        Text(word.gloss).font(Wiki.small)
                                    }.multilineTextAlignment(.leading)
                                    Spacer()
                                    Image(systemName:"chevron.right").font(.caption)
                                }.frame(minHeight:44).contentShape(Rectangle())
                            }.buttonStyle(.plain)
                        }
                    }.padding(.top,8)
                }
            }
        }.frame(maxWidth:.infinity,alignment:.leading)
    }

    @ViewBuilder private func grammar(_ card: Card) -> some View {
        if !card.paradigm.isEmpty {
            VStack(alignment:.leading,spacing:6) {
                heading("Paradigma")
                Text(card.paradigm).italic().textSelection(.enabled)
            }
        } else if let inf=card.infinitive { Text("Infinito · "+inf) }
        VStack(alignment: .leading, spacing: 0) {
            ForEach(card.sections,id:\.title) { table in
                ExpandableSection(table.title) {
                    ScrollView(.horizontal,showsIndicators:true) {
                        Grid(alignment:.leading,horizontalSpacing:0,verticalSpacing:0) {
                            GridRow {
                                cell(table.rows.first?.label=="Nominativo" ? "Caso" : "Persona",header:true)
                                cell("Singolare",header:true)
                                cell("Plurale",header:true)
                            }
                            ForEach(table.rows,id:\.label) { row in
                                GridRow {
                                    cell(row.label,header:true)
                                    cell(row.singular)
                                    cell(row.plural)
                                }.accessibilityElement(children:.combine)
                            }
                        }.padding(.vertical,9)
                    }
                }
            }
        }
    }

    private func cell(_ word:String,header:Bool=false) -> some View {
        let match = !header && word != "—" && normalized(word)==matched
        return Text(word).font(Wiki.small.weight((header || match) ? .bold : .regular))
            .fixedSize().padding(.horizontal,9).padding(.vertical,6)
            .frame(maxWidth:.infinity,alignment:.leading)
            .background(header ? colors.header : match ? colors.link.opacity(0.13) : colors.cell)
            .border(colors.line,width:0.5)
            .accessibilityLabel(word=="—" ? "Forma non proposta" : word)
    }
}

private struct Information: View {
    let lemmaCount: String
    @AppStorage(Appearance.key) private var appearance: Appearance = .system
    @Environment(\.dismiss) private var dismiss
    var body: some View {
        NavigationStack {
            ScrollView {
                VStack(alignment:.leading,spacing:16) {
                    Text("Aspetto").font(.headline)
                    Picker("Modalità",selection:$appearance) {
                        Text("Sistema").tag(Appearance.system)
                        Text("Chiara").tag(Appearance.light)
                        Text("Scura").tag(Appearance.dark)
                    }.pickerStyle(.segmented).labelsHidden()
                    Text("Latino e italiano").font(.title2.bold())
                    Text((lemmaCount.isEmpty ? "" : lemmaCount + " latini. ") + "La ricerca italiana usa i titoli, le traduzioni e alcune forme verbali frequenti. Alcuni paradigmi e alcune declinazioni sono parziali o generati automaticamente.")
                    Text("Le ricerche avvengono sul dispositivo. Preferiti e ultime 60 voci aperte sono conservati localmente.")
                    Text("Gli esempi tradotti sono stati scritti per Lessico. I passi latini sono frammenti selezionati automaticamente. Le letture possibili e i significati delle singole parole richiedono una verifica nel contesto.")
                    Text("Grammatica").font(.headline)
                    Text("Le spiegazioni italiane e le frasi di esempio di Lessico sono disponibili offline. Alcune note sono comuni a più parole o ricavate dalle tabelle. I collegamenti aprono online la fonte della regola.")
                    Link("Allen e Greenough · Grammatica latina, a cura di Meagan Ayer",destination:URL(string:"https://dcc.dickinson.edu/grammar/latin/index")!)
                    Link("Università di Bologna · La proposizione consecutiva",destination:URL(string:"https://www2.classics.unibo.it/Didattica/Programs/20092010/BNanni/034_%20Lezione%2028%20consecutiva.pdf")!)
                    Text("Origine dei dati").font(.headline)
                    Text("Collatinus, © Yves Ouvrard 2011–2017. File lemmes.la e lemmes.it. Adattamento del 13 dicembre 2026 con selezione, glosse, forme e indici locali. Dati sotto GNU GPL v3, senza garanzia.")
                    Link("Progetto Collatinus",destination:URL(string:"https://github.com/biblissima/collatinus")!)
                    Link("Lewis & Short · Perseus Digital Library",destination:URL(string:"https://github.com/PerseusDL/lexica/blob/master/CTS_XML_TEI/perseus/pdllex/lat/ls/lat.ls.perseus-eng2.xml")!)
                    Link("Perseus Digital Library",destination:URL(string:"http://www.perseus.tufts.edu/")!)
                    Text("Passi latini selezionati e adattati da Perseus Digital Library, Tufts University. CC BY-SA 4.0.")
                    Link("Licenza dei passi",destination:URL(string:"https://creativecommons.org/licenses/by-sa/4.0/")!)
                    ExpandableSection("Crediti dei passi") { Text(resource("Crediti","txt")).font(.footnote).textSelection(.enabled) }
                    Link("Temi e forme · WORDS di William Whitaker",destination:URL(string:"https://github.com/mk270/whitakers-words")!)
                    ExpandableSection("Licenza WORDS") { Text(resource("LICENCE","txt")).font(.footnote).textSelection(.enabled) }
                    ExpandableSection("Licenza GNU GPL v3") {
                        Text(resource("LICENSE",nil)).font(.footnote).textSelection(.enabled).padding(.top)
                    }
                }.frame(maxWidth:.infinity,alignment:.leading).padding(20)
            }.navigationTitle("Informazioni")
                .toolbar { ToolbarItem(placement:.confirmationAction) { Button("Fine") { dismiss() } } }
        }
        #if os(macOS)
        .frame(width:430,height:520)
        #endif
    }
    private func resource(_ name:String, _ ext:String?) -> String {
        guard let url=Bundle.main.url(forResource:name,withExtension:ext),
              let text=try? String(contentsOf:url,encoding:.utf8) else { return "Licenza non disponibile." }
        return text
    }
}
