"""Homepage interface translations; ontology descriptions come from RDF."""
# Order is shared by the static HTML and browser localization.
KEYS = 'language version docs downloads resources dashboards cq uri release_doi concept_doi repository release sitemap releases fairness registries graphs quality registered pending pilot demonstrated development english'.split()
ROWS = {
'en': 'Language|Version|Documentation|RDF distributions|Project resources|Ecosystem dashboards|Competency questions|Persistent ontology URI|Release DOI|Concept DOI|Source repository|Release|Sitemap|Ontology & Releases|FAIRness|External Registries|Knowledge Graphs|Semantic Quality|registered|pending|documentary pilot|CQ demonstrated|development|Dashboards in English',
'fr': 'Langue|Version|Documentation|Distributions RDF|Ressources du projet|Tableaux de bord|Questions de compétence|URI pérenne de l’ontologie|DOI de version|DOI de concept|Dépôt source|Publication|Plan du site|Ontologie et versions|FAIRness|Référencements externes|Graphes de connaissances|Qualité sémantique|référencés|en attente|pilote documentaire|CQ démontrées|développement|Tableaux de bord en anglais',
'es': 'Idioma|Versión|Documentación|Distribuciones RDF|Recursos del proyecto|Paneles|Preguntas de competencia|URI persistente de la ontología|DOI de versión|DOI de concepto|Repositorio fuente|Publicación|Mapa del sitio|Ontología y versiones|FAIRness|Registros externos|Grafos de conocimiento|Calidad semántica|registrados|pendientes|piloto documental|CQ demostradas|desarrollo|Paneles en inglés',
'de': 'Sprache|Version|Dokumentation|RDF-Distributionen|Projektressourcen|Dashboards|Kompetenzfragen|Persistente Ontologie-URI|Versions-DOI|Konzept-DOI|Quellrepository|Veröffentlichung|Sitemap|Ontologie und Versionen|FAIRness|Externe Register|Wissensgraphen|Semantische Qualität|registriert|ausstehend|Dokumentationspilot|CQ demonstriert|Entwicklung|Dashboards auf Englisch',
'it': 'Lingua|Versione|Documentazione|Distribuzioni RDF|Risorse del progetto|Dashboard|Domande di competenza|URI persistente dell’ontologia|DOI della versione|DOI del concetto|Repository sorgente|Pubblicazione|Mappa del sito|Ontologia e versioni|FAIRness|Registri esterni|Grafi di conoscenza|Qualità semantica|registrati|in attesa|pilota documentale|CQ dimostrate|sviluppo|Dashboard in inglese',
'pt': 'Idioma|Versão|Documentação|Distribuições RDF|Recursos do projeto|Painéis|Questões de competência|URI persistente da ontologia|DOI da versão|DOI do conceito|Repositório fonte|Publicação|Mapa do site|Ontologia e versões|FAIRness|Registos externos|Grafos de conhecimento|Qualidade semântica|registados|pendentes|piloto documental|CQ demonstradas|desenvolvimento|Painéis em inglês',
'ru': 'Язык|Версия|Документация|Дистрибутивы RDF|Ресурсы проекта|Панели мониторинга|Вопросы компетентности|Постоянный URI онтологии|DOI версии|DOI концепции|Репозиторий|Релиз|Карта сайта|Онтология и версии|FAIRness|Внешние реестры|Графы знаний|Семантическое качество|зарегистрировано|в ожидании|документальный пилот|CQ продемонстрировано|разработка|Панели на английском',
'ar': 'اللغة|الإصدار|التوثيق|توزيعات RDF|موارد المشروع|لوحات المعلومات|أسئلة الكفاءة|معرف الأنطولوجيا الدائم|DOI الإصدار|DOI المفهوم|مستودع المصدر|الإصدار المنشور|خريطة الموقع|الأنطولوجيا والإصدارات|FAIRness|السجلات الخارجية|رسوم المعرفة البيانية|الجودة الدلالية|مسجلة|قيد الانتظار|مشروع توثيقي تجريبي|أسئلة مثبتة|التطوير|لوحات المعلومات بالإنجليزية',
'zh': '语言|版本|文档|RDF 分发|项目资源|仪表板|能力问题|本体永久 URI|版本 DOI|概念 DOI|源代码仓库|发布版本|站点地图|本体与版本|FAIRness|外部注册库|知识图谱|语义质量|已登记|待处理|文档试点|已演示 CQ|开发阶段|仪表板为英文',
'ja': '言語|バージョン|ドキュメント|RDF 配布|プロジェクト資料|ダッシュボード|能力質問|オントロジーの永続 URI|版 DOI|概念 DOI|ソースリポジトリ|リリース|サイトマップ|オントロジーと版|FAIRness|外部レジストリ|知識グラフ|意味的品質|登録済み|保留中|文書化パイロット|実証済み CQ|開発段階|ダッシュボードは英語',
'hi': 'भाषा|संस्करण|दस्तावेज़|RDF वितरण|परियोजना संसाधन|डैशबोर्ड|क्षमता प्रश्न|ऑन्टोलॉजी का स्थायी URI|संस्करण DOI|अवधारणा DOI|स्रोत रिपॉज़िटरी|रिलीज़|साइटमैप|ऑन्टोलॉजी और संस्करण|FAIRness|बाहरी रजिस्ट्रियाँ|ज्ञान ग्राफ़|अर्थगत गुणवत्ता|पंजीकृत|लंबित|दस्तावेज़ी पायलट|प्रदर्शित CQ|विकास|डैशबोर्ड अंग्रेज़ी में',
}

def translations():
    assert all(len(row.split('|')) == len(KEYS) for row in ROWS.values())
    result = {lang: dict(zip(KEYS, row.split('|'))) for lang, row in ROWS.items()}
    extras = {
        'en': 'Ontology URI|Version IRI|Version DOI|Roadmap|License|Contributing',
        'fr': 'URI de l’ontologie|IRI de version|DOI de version|Feuille de route|Licence|Contribuer',
        'es': 'URI de la ontología|IRI de versión|DOI de versión|Hoja de ruta|Licencia|Contribuir',
        'de': 'Ontologie-URI|Versions-IRI|Versions-DOI|Roadmap|Lizenz|Mitwirken',
        'it': 'URI dell’ontologia|IRI della versione|DOI della versione|Roadmap|Licenza|Contribuire',
        'pt': 'URI da ontologia|IRI da versão|DOI da versão|Roteiro|Licença|Contribuir',
        'ru': 'URI онтологии|IRI версии|DOI версии|Дорожная карта|Лицензия|Участие',
        'ar': 'URI الأنطولوجيا|IRI الإصدار|DOI الإصدار|خارطة الطريق|الترخيص|المساهمة',
        'zh': '本体 URI|版本 IRI|版本 DOI|路线图|许可证|参与贡献',
        'ja': 'オントロジー URI|版 IRI|版 DOI|ロードマップ|ライセンス|貢献',
        'hi': 'ऑन्टोलॉजी URI|संस्करण IRI|संस्करण DOI|कार्ययोजना|लाइसेंस|योगदान',
    }
    for lang, row in extras.items():
        result[lang].update(zip('uri version_iri release_doi roadmap license contributing'.split(), row.split('|')))
    return result
