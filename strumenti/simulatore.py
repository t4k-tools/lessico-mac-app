"""Prepara iOS e avvia Lessico sul simulatore locale, senza cambiare xcode-select."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
STORE = 'https://apps.apple.com/it/app/xcode/id497799835'


def output(*args):
    return subprocess.check_output(args, text=True).strip()


def select_xcode():
    selected = os.environ.get('DEVELOPER_DIR') or output('xcode-select', '-p')
    for path in (Path(selected), Path('/Applications/Xcode.app'), Path.home()/'Applications/Xcode.app'):
        dev = path/'Contents/Developer' if path.suffix=='.app' else path
        if (dev/'usr/bin/xcodebuild').is_file():
            os.environ['DEVELOPER_DIR'] = str(dev)
            return dev
    print('Installa Xcode dal Mac App Store, aprilo e completa la configurazione.')
    print('Poi riapri Avvia simulatore.command.\n'+STORE, flush=True)
    if subprocess.run(['open', 'macappstore://itunes.apple.com/app/id497799835']).returncode:
        subprocess.run(['open', STORE])
    raise SystemExit(1)


def ios_runtimes(inventory, minimum):
    versions = []
    for runtime in inventory['runtimes']:
        if runtime['identifier'].startswith('com.apple.CoreSimulator.SimRuntime.iOS-') and runtime['isAvailable']:
            version = tuple(map(int, runtime['version'].split('.')))
            if version[0] >= minimum:
                versions.append((version,runtime))
    return [r for _,r in sorted(versions,key=lambda item:item[0],reverse=True)]


def iphone(inventory, runtimes):
    phones = []
    for runtime in runtimes:
        for device in inventory['devices'].get(runtime['identifier'], []):
            if device['isAvailable'] and device.get('deviceTypeIdentifier','').startswith('com.apple.CoreSimulator.SimDeviceType.iPhone-'):
                phones.append(device)
    if phones:
        return next((d for d in phones if d['state']=='Booted'),phones[0])['udid']
    for runtime in runtimes:
        for model in runtime.get('supportedDeviceTypes',[]):
            if model['identifier'].startswith('com.apple.CoreSimulator.SimDeviceType.iPhone-'):
                return output('xcrun','simctl','create','iPhone Lessico',model['identifier'],runtime['identifier'])
    raise SystemExit('Crea un iPhone in Xcode → Window → Devices and Simulators → Simulators e riprova.')


def main():
    os.chdir(ROOT)
    dev = select_xcode()
    if subprocess.run(['xcodebuild','-checkFirstLaunchStatus']).returncode:
        subprocess.run(['open',str(dev.parent.parent)])
        raise SystemExit('Completa il primo avvio di Xcode, scegli iOS e riprova.')
    config = dict(line.split(' = ',1) for line in (ROOT/'App/Lessico.xcconfig').read_text().splitlines() if ' = ' in line)
    minimum = int(config['IPHONEOS_DEPLOYMENT_TARGET'].split('.')[0])
    inventory = json.loads(output('xcrun','simctl','list','--json'))
    runtimes = ios_runtimes(inventory,minimum)
    sdk = subprocess.run(['xcrun','--sdk','iphonesimulator','--show-sdk-path'],stdout=subprocess.DEVNULL)
    if not runtimes or sdk.returncode:
        print('Scarico i componenti Apple per il simulatore iOS. Il download può richiedere diversi GB.',flush=True)
        subprocess.run(['xcodebuild','-downloadPlatform','iOS'],check=True)
        inventory = json.loads(output('xcrun','simctl','list','--json'))
        runtimes = ios_runtimes(inventory,minimum)
        if not runtimes:
            raise SystemExit('Controlla il download di iOS in Xcode → Settings → Components e riprova.')
    udid = iphone(inventory,runtimes)
    derived = Path(tempfile.gettempdir())/'LessicoDerived'
    subprocess.run(['xcodebuild','-project','Lessico.xcodeproj','-scheme','Lessico','-configuration','Debug',
                    '-destination','platform=iOS Simulator,id='+udid,'-derivedDataPath',str(derived),'build'],check=True)
    app = derived/'Build/Products/Debug-iphonesimulator/Lessico.app'
    subprocess.run(['xcrun','simctl','bootstatus',udid,'-b'],check=True)
    subprocess.run(['open',str(dev/'Applications/Simulator.app'),'--args','-CurrentDeviceUDID',udid],check=True)
    subprocess.run(['xcrun','simctl','install',udid,str(app)],check=True)
    subprocess.run(['xcrun','simctl','launch','--terminate-running-process',udid,config['PRODUCT_BUNDLE_IDENTIFIER']],check=True)
    print('Lessico avviato. Prova intra, ăcer e legendum.')


if __name__=='__main__':
    try:
        main()
    except (OSError,subprocess.CalledProcessError) as error:
        print('Avvio interrotto.',error,file=sys.stderr)
        sys.exit(1)
