// Lo stato riguarda la copia sul dispositivo su cui è aperto il dizionario.
(async () => {
  const status = document.getElementById('offline-status');
  const reload = document.getElementById('refresh-app');
  const warn = () => {status.textContent = 'Copia offline non disponibile. Riprova con una connessione attiva e spazio libero.'};
  reload.onclick = () => location.reload();
  if (!document.documentElement.dataset.lessico) {
    status.textContent = 'Caricamento interrotto. Verifica la connessione.';
    reload.hidden = false;
    return;
  }
  if (!('serviceWorker' in navigator) || !window.isSecureContext) {
    warn();
    return;
  }
  status.textContent = 'Salvataggio per la consultazione offline…';
  let registration;
  function check() {
    const worker = registration.active;
    if (!worker) return;
    const channel = new MessageChannel();
    channel.port1.onmessage = ({data}) => {
      if (!data.ready) return warn();
      const changed = data.version !== document.querySelector('meta[name=lessico-version]').content;
      status.textContent = changed ? 'Nuova versione pronta.' : 'Disponibile offline su questo dispositivo';
      reload.hidden = !changed;
      channel.port1.close();
    };
    worker.postMessage('lessico-status',[channel.port2]);
  }
  try {
    registration = await navigator.serviceWorker.register('/sw.js',{updateViaCache:'none'});
    navigator.serviceWorker.addEventListener('controllerchange',check);
    const worker = registration.installing;
    if (worker) worker.addEventListener('statechange',() => {
      if (worker.state==='redundant' && !registration.active) warn();
    });
    if (!worker && !registration.active && !registration.waiting) return warn();
    await navigator.serviceWorker.ready;
    check();
    window.addEventListener('online',() => registration.update().catch(()=>{}));
    document.addEventListener('visibilitychange',() => {
      if (!document.hidden) {
        check();
        if (navigator.onLine) registration.update().catch(()=>{});
      }
    });
  } catch { warn(); }
})();
