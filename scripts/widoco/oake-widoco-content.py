# -*- coding: utf-8 -*-
"""Replace WIDOCO's generic introduction and references, keeping the RDF intact."""
from pathlib import Path
from datetime import datetime
import html
import re
import shutil
import sys
import zipfile

CONTENT = {
'en': ('OAKE is a lightweight OWL ontology designed to connect professional and amateur astronomy and citizen science. It follows a reuse-first approach, building on existing semantic standards and domain vocabularies rather than replacing them. Its goal is to support interoperability between independent knowledge graphs describing astronomical organisations, observing networks, instruments and activities. Allsky and STARS4ALL (TESS-W photometers) are initial pilot use cases. Future connections may include other observing networks, observatories and scientific archives.', 'OAKE source code and documentation', 'OAKE 0.1.1 archival record'),
'fr': ("OAKE est une ontologie OWL légère conçue pour relier l’astronomie professionnelle, l’astronomie amateur et les sciences participatives. Elle privilégie la réutilisation des standards sémantiques et des vocabulaires métiers existants plutôt que leur remplacement. Son objectif est de favoriser l’interopérabilité entre des graphes de connaissances indépendants décrivant les organisations astronomiques, les réseaux d’observation, les instruments et les activités. Allsky et STARS4ALL (photomètres TESS-W) constituent les premiers cas d’usage pilotes. D’autres réseaux d’observation, observatoires et archives scientifiques pourront être reliés à terme.", 'Code source et documentation d’OAKE', 'Notice d’archivage d’OAKE 0.1.1'),
'es': ('OAKE es una ontología OWL ligera diseñada para conectar la astronomía profesional y aficionada con la ciencia ciudadana. Prioriza la reutilización de estándares semánticos y vocabularios de dominio existentes en lugar de sustituirlos. Su objetivo es facilitar la interoperabilidad entre grafos de conocimiento independientes que describen organizaciones astronómicas, redes de observación, instrumentos y actividades. Allsky y STARS4ALL (fotómetros TESS-W) son los primeros casos de uso piloto. En el futuro podrían incorporarse otras redes de observación, observatorios y archivos científicos.', 'Código fuente y documentación de OAKE', 'Registro de archivo de OAKE 0.1.1'),
'de': ('OAKE ist eine leichtgewichtige OWL-Ontologie, die professionelle Astronomie, Amateurastronomie und Bürgerwissenschaft miteinander verbinden soll. Sie setzt auf die Wiederverwendung bestehender semantischer Standards und Fachvokabulare, anstatt diese zu ersetzen. Ihr Ziel ist die Interoperabilität unabhängiger Wissensgraphen, die astronomische Organisationen, Beobachtungsnetzwerke, Instrumente und Aktivitäten beschreiben. Allsky und STARS4ALL (TESS-W-Photometer) sind erste Pilotanwendungsfälle. Künftig könnten weitere Beobachtungsnetzwerke, Observatorien und wissenschaftliche Archive angebunden werden.', 'Quellcode und Dokumentation von OAKE', 'Archivdatensatz zu OAKE 0.1.1'),
'it': ('OAKE è un’ontologia OWL leggera progettata per collegare l’astronomia professionale e amatoriale con la scienza partecipata. Privilegia il riutilizzo degli standard semantici e dei vocabolari di dominio esistenti, anziché sostituirli. Il suo obiettivo è favorire l’interoperabilità tra grafi di conoscenza indipendenti che descrivono organizzazioni astronomiche, reti di osservazione, strumenti e attività. Allsky e STARS4ALL (fotometri TESS-W) sono i primi casi d’uso pilota. In futuro potrebbero essere collegate altre reti di osservazione, osservatori e archivi scientifici.', 'Codice sorgente e documentazione di OAKE', 'Record di archiviazione di OAKE 0.1.1'),
'pt': ('OAKE é uma ontologia OWL leve concebida para ligar a astronomia profissional e amadora à ciência cidadã. Privilegia a reutilização de normas semânticas e vocabulários de domínio existentes, em vez de os substituir. O seu objetivo é facilitar a interoperabilidade entre grafos de conhecimento independentes que descrevem organizações astronómicas, redes de observação, instrumentos e atividades. Allsky e STARS4ALL (fotómetros TESS-W) são os primeiros casos de uso piloto. Futuramente, poderão ser ligadas outras redes de observação, observatórios e arquivos científicos.', 'Código-fonte e documentação de OAKE', 'Registo de arquivo de OAKE 0.1.1'),
'ru': ('OAKE — облегчённая онтология OWL, предназначенная для объединения профессиональной и любительской астрономии, а также гражданской науки. Она ориентирована на повторное использование существующих семантических стандартов и предметных словарей, а не на их замену. Её цель — обеспечить интероперабельность независимых графов знаний, описывающих астрономические организации, наблюдательные сети, инструменты и виды деятельности. Allsky и STARS4ALL (фотометры TESS-W) являются первыми пилотными сценариями использования. В дальнейшем могут быть подключены другие наблюдательные сети, обсерватории и научные архивы.', 'Исходный код и документация OAKE', 'Архивная запись OAKE 0.1.1'),
'ar': ('OAKE أنطولوجيا خفيفة مبنية على OWL، صُممت لربط علم الفلك الاحترافي وعلم الفلك للهواة بعلم المواطن. وتعطي الأولوية لإعادة استخدام المعايير الدلالية والمفردات المتخصصة القائمة بدلاً من استبدالها. وتهدف إلى تعزيز قابلية التشغيل البيني بين رسوم بيانية معرفية مستقلة تصف المؤسسات الفلكية وشبكات الرصد والأجهزة والأنشطة. ويشكل كل من Allsky وSTARS4ALL (أجهزة القياس الضوئي TESS-W) حالتي استخدام تجريبيتين أوليتين. وقد تشمل الروابط المستقبلية شبكات رصد ومراصد وأرشيفات علمية أخرى.', 'الشيفرة المصدرية ووثائق OAKE', 'سجل أرشفة OAKE 0.1.1'),
'zh': ('OAKE 是一个轻量级 OWL 本体，旨在连接专业天文学、业余天文学和公民科学。它优先复用现有语义标准和领域词表，而非取而代之。其目标是促进描述天文组织、观测网络、仪器和活动的独立知识图谱之间的互操作性。Allsky 和 STARS4ALL（TESS-W 光度计）是首批试点用例。未来还可连接其他观测网络、天文台和科学档案库。', 'OAKE 源代码和文档', 'OAKE 0.1.1 存档记录'),
'ja': ('OAKE は、専門天文学、アマチュア天文学、市民科学をつなぐために設計された軽量な OWL オントロジーです。既存のセマンティック標準や分野別語彙を置き換えるのではなく、その再利用を優先します。天文関連組織、観測ネットワーク、機器、活動を記述する独立した知識グラフ間の相互運用性を高めることが目的です。Allsky と STARS4ALL（TESS-W 測光器）は初期の試験的ユースケースです。将来的には、ほかの観測ネットワーク、天文台、科学アーカイブとの連携も想定しています。', 'OAKE のソースコードとドキュメント', 'OAKE 0.1.1 のアーカイブ記録'),
'hi': ('OAKE एक हल्की OWL ऑन्टोलॉजी है, जिसे पेशेवर खगोल विज्ञान, शौकिया खगोल विज्ञान और नागरिक विज्ञान को जोड़ने के लिए तैयार किया गया है। यह मौजूदा सिमैंटिक मानकों और विषय-विशिष्ट शब्दावलियों को बदलने के बजाय उनके पुनः उपयोग को प्राथमिकता देती है। इसका उद्देश्य खगोलीय संगठनों, प्रेक्षण नेटवर्कों, उपकरणों और गतिविधियों का वर्णन करने वाले स्वतंत्र ज्ञान ग्राफ़ों के बीच अंतरसंचालनीयता को बढ़ावा देना है। Allsky और STARS4ALL (TESS-W फोटोमीटर) इसके शुरुआती पायलट उपयोग-प्रकरण हैं। भविष्य में अन्य प्रेक्षण नेटवर्कों, वेधशालाओं और वैज्ञानिक अभिलेखागारों को भी जोड़ा जा सकता है।', 'OAKE का स्रोत कोड और दस्तावेज़ीकरण', 'OAKE 0.1.1 का अभिलेख रिकॉर्ड'),
}
SPAN = re.compile(r'(<span\s+class=[\'\"]markdown[\'\"][^>]*>)(.*?)(</span\s*>)', re.I | re.S)
ESC = re.compile(r'\\(u[0-9A-Fa-f]{4}|.)', re.S)
def unescape_prop(value):
    def sub(m):
        x = m.group(1)
        if x.startswith('u') and len(x) == 5:
            return chr(int(x[1:], 16))
        return {'n':'\n','r':'\r','t':'\t','f':'\f'}.get(x, x)
    return ESC.sub(sub, value)

def properties(raw):
    try:
        text = raw.decode('utf-8-sig')
    except UnicodeDecodeError:
        text = raw.decode('latin-1')
    # Java properties may continue on the next line with a trailing backslash.
    text = re.sub(r'(?<!\\)\\\r?\n[ \t]*', '', text)
    return {m.group(1): unescape_prop(m.group(2)) for m in re.finditer(r'^\s*([\w]+)\s*[=:]\s*([^\r\n]*)', text, re.M)}

def norm(s):
    return ' '.join(html.unescape(s).split())

def placeholder(props, key):
    match = SPAN.search(props.get(key, ''))
    return norm(match.group(2)) if match else ''

def patch(text, old_values, new_values):
    results = []
    for old_set, new in zip(old_values, new_values):
        target = norm(new)
        matches = [m for m in SPAN.finditer(text) if norm(m.group(2)) in old_set and norm(m.group(2))]
        if len(matches) == 1:
            m = matches[0]
            text = text[:m.start(2)] + '\n' + html.escape(new, quote=False) + '\n' + text[m.end(2):]
            results.append('OK')
        elif not matches and any(norm(m.group(2)) == target for m in SPAN.finditer(text)):
            results.append('ALREADY OK')
        else:
            results.append('CHECK (not found or ambiguous)')
    return text, results

def main():
    root = Path.cwd()
    doc = root / 'oake-doc-0.1.1' / 'doc'
    jar = root / 'widoco-i18n.jar'
    if not doc.is_dir() or not jar.is_file():
        sys.exit('Run from your WIDOCO directory: documentation or widoco-i18n.jar not found.')
    backup = root / ('oake-html-backup-' + datetime.now().strftime('%Y%m%d-%H%M%S-%f'))
    ok = True
    with zipfile.ZipFile(jar) as z:
        en = properties(z.read('widoco/en.properties'))
        for lang, (intro, source, archive) in CONTENT.items():
            page = doc / f'index-{lang}.html'
            if not page.is_file():
                print(f'{lang}: MISSING PAGE'); ok = False; continue
            try:
                props = properties(z.read(f'widoco/{lang}.properties'))
            except KeyError:
                print(f'{lang}: MISSING LANGUAGE RESOURCE'); ok = False; continue
            keys = ('introPlaceHolder','referencesPlaceHolder')
            old = [{placeholder(props, key), placeholder(en, key)} - {''} for key in keys]
            refs = '\n'.join([
                f'- [{source}](https://github.com/astrosemantics/oake)',
                f'- [{archive} (Zenodo)](https://doi.org/10.5281/zenodo.25158234)',
                '- [OWL 2 Web Ontology Language](https://www.w3.org/TR/owl2-overview/)',
                '- [W3C Organization Ontology (ORG)](https://www.w3.org/TR/vocab-org/)',
                '- [PROV-O: The PROV Ontology](https://www.w3.org/TR/prov-o/)',
                '- [Time Ontology in OWL](https://www.w3.org/TR/owl-time/)',
                '- [SKOS Simple Knowledge Organization System](https://www.w3.org/TR/skos-reference/)',
            ])
            original = page.read_bytes().decode('utf-8-sig')
            new, statuses = patch(original, old, (intro, refs))
            if new != original:
                backup.mkdir(exist_ok=True)
                shutil.copy2(page, backup / page.name)
                page.write_bytes(new.encode('utf-8'))
            print(f'{lang}: Introduction {statuses[0]} | References {statuses[1]}')
            if any(s.startswith('CHECK') for s in statuses): ok = False
    if backup.exists(): print('Original HTML files backed up to:', backup)
    print('RDF files were not changed.')
    if not ok: sys.exit(1)

if __name__ == '__main__':
    main()
