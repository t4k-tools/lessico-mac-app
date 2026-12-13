// Test locale su macOS del documento HTML offline, con il motore WebKit di sistema.
// clang -Wno-deprecated-declarations -fobjc-arc -framework AppKit -framework WebKit strumenti/VerificaLayout.m -o /private/tmp/lessico-layout
#import <WebKit/WebKit.h>
#import <AppKit/AppKit.h>

static void settle(void) {
    [[NSRunLoop currentRunLoop] runUntilDate:[NSDate dateWithTimeIntervalSinceNow:.08]];
}
static NSString *js(WebView *web, NSString *script) {
    NSString *value=[web stringByEvaluatingJavaScriptFromString:script];
    settle();
    return value;
}
int main(int argc,char **argv) {
    @autoreleasepool {
        [NSApplication sharedApplication];
        NSString *html=[NSString stringWithContentsOfFile:@"Dizionario.html" encoding:NSUTF8StringEncoding error:nil];
        if (!html) return 2;
        BOOL ok=YES;
        for (int dark=0;dark<2;dark++) {
        for (NSNumber *size in @[@320,@390,@768,@1280]) {
            int width=size.intValue;
            WebView *web=[[WebView alloc] initWithFrame:NSMakeRect(0,0,width,860) frameName:nil groupName:nil];
            [[web mainFrame] loadHTMLString:html baseURL:nil];
            for(int i=0;i<60 && ([web isLoading]||i<2);i++) settle();
            // Usa il comando reale anche quando WebKit ha una preferenza iniziale diversa.
            js(web,[NSString stringWithFormat:@"if(document.documentElement.dataset.theme!=='%@')document.querySelector('#theme').click()",dark?@"dark":@"light"]);
            for(NSString *term in @[@"puellae",@"tuli",@"amavissent",@"legendum",@"afferri",@"quem",@"adulescentulus"]) {
                js(web,[NSString stringWithFormat:@"field.value='%@';refresh();document.querySelector('article summary').click()",term]);
                js(web,@"document.querySelectorAll('article:first-child .extra details').forEach(d=>d.open=true)");
                if ([term isEqual:@"puellae"]) {
                    NSString *changed=js(web,@"(()=>{const b=document.querySelector('#theme'),d=document.querySelector('article details'),bg=()=>getComputedStyle(document.body).backgroundColor,old=bg();b.click();const changed=bg()!==old;b.click();return String(changed&&bg()===old&&d.open&&d.querySelector('table').offsetWidth>0&&field.value==='puellae'&&b.offsetWidth>=44&&b.offsetHeight>=44)})()");
                    if (![changed isEqual:@"true"]) ok=NO;
                }
                NSString *result=js(web,@"JSON.stringify({lessons:document.querySelectorAll('details[open] .lesson a[href^=https]').length,paper:getComputedStyle(document.body).backgroundColor,width:innerWidth,scroll:document.documentElement.scrollWidth,lemma:document.querySelector('.line strong')?.textContent,tables:document.querySelectorAll('table').length,split:[...document.querySelectorAll('td')].filter(c=>c.offsetHeight>46||c.scrollWidth>c.clientWidth+1).length,heading:getComputedStyle(document.querySelector('h1')).fontFamily})");
                printf("%s %s\n",term.UTF8String,result.UTF8String);
                NSDictionary *metrics=result.length?[NSJSONSerialization JSONObjectWithData:[result dataUsingEncoding:NSUTF8StringEncoding] options:0 error:nil]:nil;
                if (![metrics[@"lessons"] intValue] || ![metrics[@"tables"] intValue] || [metrics[@"width"] intValue]!=width ||
                    [metrics[@"scroll"] intValue]>width || [metrics[@"split"] intValue]!=0) ok=NO;
                if (![metrics[@"paper"] isEqual:dark?@"rgb(16, 20, 24)":@"rgb(255, 255, 255)"]) ok=NO;
                if(argc>1 && [term isEqual:@"puellae"] && (width==390||width==1280)) {
                    NSView *view=web.mainFrame.frameView.documentView;
                    CGFloat bottom=[js(web,@"String(Math.ceil(document.querySelector('table').getBoundingClientRect().bottom)+20)") doubleValue];
                    NSRect rect=NSMakeRect(0,0,width,MIN(view.bounds.size.height,bottom));
                    NSBitmapImageRep *bitmap=[view bitmapImageRepForCachingDisplayInRect:rect];
                    if(bitmap) {
                        [view cacheDisplayInRect:rect toBitmapImageRep:bitmap];
                        [[bitmap representationUsingType:NSBitmapImageFileTypePNG properties:@{}] writeToFile:[NSString stringWithFormat:@"%s-%d%@.png",argv[1],width,dark?@"-scuro":@""] atomically:YES];
                    }
                }
                // Verifica il bersaglio reale della freccia, del testo e del margine destro.
                NSString *targets = js(web,
                    @"(()=>{const headers=[...document.querySelectorAll('article:first-child .extra summary,footer summary')];"
                    "for(const h of headers){"
                    " const d=h.parentElement,initial=d.open;"
                    " for(const pos of [0.03,0.35,0.97]){"
                    "  h.scrollIntoView({block:'center'});"
                    "  const r=h.getBoundingClientRect();"
                    "  if(r.height<48||r.width<d.clientWidth-2)return 'size '+h.textContent;"
                    "  const target=document.elementFromPoint(r.left+r.width*pos,r.top+r.height/2);"
                    "  if(target?.closest('summary')!==h)return 'hit '+pos+' '+h.textContent;"
                    "  target.click();if(d.open===initial)return 'toggle '+h.textContent;"
                    "  h.click();if(d.open!==initial)return 'restore '+h.textContent;"
                    " }"
                    "}window.scrollTo(0,0);return headers.length>1?'ok':'empty'})()");
                if (![targets isEqual:@"ok"]) {
                    fprintf(stderr,"Sezioni %s %d: %s\n",term.UTF8String,width,targets.UTF8String);
                    ok=NO;
                }
            }
            js(web,@"field.value='nemo';refresh();document.querySelector('article summary').click()");
            js(web,@"document.querySelector('article .it-link').click()");
            NSString *italianOK=js(web,@"(()=>{const d=document.querySelector('#italian-dialog'), c=document.querySelector('#italian-content');return String(d.open&&c.textContent.includes('ne ipse unus')&&c.textContent.includes('Neminem video')&&c.scrollWidth<=c.clientWidth+1&&d.getBoundingClientRect().right<=innerWidth)})()");
            if (![italianOK isEqual:@"true"]) {fprintf(stderr,"Dizionario italiano %d\n",width);ok=NO;}
            if(argc>1 && width==390) {
                NSRect rect=NSMakeRect(0,0,width,860);
                NSBitmapImageRep *bitmap=[web bitmapImageRepForCachingDisplayInRect:rect];
                if(bitmap) {
                    [web cacheDisplayInRect:rect toBitmapImageRep:bitmap];
                    [[bitmap representationUsingType:NSBitmapImageFileTypePNG properties:@{}] writeToFile:[NSString stringWithFormat:@"%s-nessuno%@.png",argv[1],dark?@"-scuro":@""] atomically:YES];
                }
            }
            js(web,@"document.querySelector('#close-italian').click()");
            if (![js(web,@"String(!document.querySelector('#italian-dialog').open && document.querySelector('article details').open && field.value==='nemo')") isEqual:@"true"]) ok=NO;
            js(web,@"field.value='a';refresh();document.querySelector('article summary').click()");
            js(web,@"document.querySelector('#more').click()");
            if (![js(web,@"String(document.querySelectorAll('article').length===60&&document.querySelector('article details').open)") isEqual:@"true"]) ok=NO;
            js(web,@"list.children[40].querySelector('summary').click();list.children[40].scrollIntoView()");
            js(web,@"window.beforeSaved=scrollY;document.querySelector('#saved').click()");
            js(web,@"document.querySelector('#saved').click()");
            NSString *restored=js(web,@"String(list.children.length===60&&list.children[40].querySelector('details').open&&window.beforeSaved>0&&Math.abs(scrollY-window.beforeSaved)<2)");
            if (![restored isEqual:@"true"]) { NSLog(@"Ripristino fallito a %d",width); ok=NO; }
            js(web,@"mode='it';field.value='bicchiere';refresh();document.querySelector('#italian-hits button').click()");
            NSString *title=js(web,@"String(dialog.open&&document.querySelector('#italian-content h2').textContent==='bicchiere'&&!document.querySelector('#list article')&&document.documentElement.scrollWidth<=innerWidth)");
            if (![title isEqual:@"true"]) { NSLog(@"Titolo italiano fallito a %d",width); ok=NO; }
            js(web,@"document.querySelector('#close-italian').click();mode='auto'");
            js(web,@"document.querySelector('#clear').click()");
            if (![js(web,@"String(field.value==='' && document.querySelector('#clear').hidden)") isEqual:@"true"]) ok=NO;
            [web close];
        }
        }
        return ok?0:1;
    }
}
