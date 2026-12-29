"""Russian messages.

The only file in the shipped package where Russian is the point rather than an
oversight: it is switched on by the reader, not left behind by the author.

Keys must match `en.py` exactly — `tests/test_i18n.py` compares both the key
sets and the placeholders inside each entry. A translation that quietly drops
`{n}` produces a sentence with a hole in it, and in a report about someone's
health a hole reads as a number that was never measured.
"""
from __future__ import annotations

MESSAGES = {
    "prs.matched.refresh": "Можно проверить исследовательскую оценку PGS000319 по уже прочитанным строкам. Для первого расчёта потребуется загрузить открытую группу сравнения (около 290 МБ).",
    "prs.matched.result.one": "около P{rank} по {rows} прочитанной строке",
    "prs.matched.result.few": "около P{rank} по {rows} прочитанным строкам",
    "prs.matched.result.many": "около P{rank} по {rows} прочитанным строкам",
    "prs.matched.reference": "Те же строки оценены у мужчин европейского происхождения. Размер группы сравнения — {n}. Процентиль показывает место в группе сравнения. Вероятность смерти и продолжительность жизни эта оценка не определяет.",
    "prs.matched.unstable": "Оценка по прочитанным строкам недостаточно устойчива, чтобы показать процентиль.",
    "prs.matched.reference_unavailable": "Для оценки нужна проверенная группа сравнения. Повторите расчёт, когда её данные будут доступны.",
    "system.membership.reason": "Почему ген входит в эту Систему",
    'gene_review.title': "Таблица генов для врача",
    'gene_review.sheet': "Таблица генов",
    'gene_review.systems': "Системы",
    'gene_review.gene': "Ген",
    'gene_review.variant': "Вариант",
    'gene_review.studied': "Изученный аллель или сравнение",
    'gene_review.reading': "Ваш генотип",
    'gene_review.quality': "Качество чтения",
    'gene_review.match': "Ваш результат по изученному варианту",
    'gene_review.meaning': "Что известно об изученном варианте",
    'gene_review.labs': "Связанные измерения",
    'gene_review.evidence': "Scholion · тип данных",
    'gene_review.sources': "Источники и дата проверки",
    'gene_review.clinvar': "ClinVar · классификация варианта",
    'gene_review.gencc': "GenCC · достоверность связи гена с заболеванием",
    'gene_review.snapshot': "Снимок GenCC от {date}",
    'gene_review.clinical': "Клиническая классификация",
    'gene_review.association': "Исследовательская ассоциация",
    'gene_review.molecular': "Молекулярное исследование",
    'gene_review.confirmed': "Подтверждённое чтение",
    'gene_review.unconfirmed': "Сопоставление недоступно",
    'gene_review.no_frame': "Запись аллеля исследования не сопоставлена",
    'gene_review.review': "Источник требует пересмотра",
    'gene_review.no_reading': "Генотип не подтверждён",
    'gene_review.missing_row': "Нет явного генотипа в этой позиции",
    'gene_review.explicit_reference': "Референс подтверждён чтением",
    'gene_review.vcf_call': "Прочитан из VCF",
    'gene_review.study_frame': "в записи исследования",
    'gene_review.transcript': "транскрипт",
    'gene_review.allele_absent': "Аллель {allele} не обнаружен",
    'gene_review.allele_one': "Обнаружена 1 копия аллеля {allele}",
    'gene_review.allele_two': "Обнаружены 2 копии аллеля {allele}",
    'gene_review.checked': "Проверено {date}",
    'gene_review.selection': "Варианты из списка, предложенного врачом для разбора. В первом столбце указаны связанные системы Scholion. По нему можно отфильтровать таблицу в Excel.",
    'gene_review.system_comparison': "Сравнение в источнике — {allele}. {match}.",
    'gene_review.study_sources': "Источники сопоставления",
    'gene_review.measurement_context': "Какие показатели помогают оценить контекст",
    'gene_review.discuss_option': "Возможная рекомендация для обсуждения с врачом",
    'gene_review.option_evidence.guideline': "Клинические рекомендации при указанных условиях",
    'gene_review.option_evidence.research': "Исследовательские данные для обсуждения",
    'gene_review.study_group': "Ваш генотип совпадает с группой {genotype} в исследовании",
    'gene_review.outside_study_groups': "Вашего генотипа не было среди сравниваемых групп",
    'gene_review.notice': "Сравнения относятся к изученным популяциям или моделям. Измерения приведены рядом для обсуждения. Число копий аллеля не определяет величину личного эффекта.",
    'gene_review.unknown': "Нет проверенных строк для",
    'gene_review.filter': "Гены или rsID через запятую",
    'gene_review.show': "Показать таблицу",
    'gene_review.download': "Скачать Excel",
    'gene_review.failed': "Не удалось загрузить таблицу генов",
    'genotype_reference.vcf': 'Аллели из проверенной исходной записи VCF',
    'genotype_reference.finding': 'Аллели из сохранённой записи о варианте',
    'genotype_reference.position': 'Позиция в геноме: {position}',
    'genotype_reference.record': 'Запись о варианте (dbSNP)',
    'genotype_reference.unavailable': 'Для этой позиции нет подтверждённого набора референсных и альтернативных аллелей.',
    'genotype_reference.depth_unknown': 'Глубина чтения не указана.',
    'genotype_reference.quality': 'Качество генотипа (GQ): {value}',
    'genotype_reference.resolved_position': 'Аллели проверенной позиции генома',
    'genotype_reference.mapped_vcf': 'Исходная запись VCF, позиция из сохранённой таблицы соответствий',
    'genotype_reference.title': 'Расшифровка генотипов',
    'genotype_reference.reference_homozygous': 'референсная гомозигота',
    'genotype_reference.alternative_homozygous': 'альтернативная гомозигота',
    'genotype_reference.heterozygous': 'гетерозигота',
    'genotype_reference.notice': 'Референс последовательности, а не диапазон нормы. Число альтернативных копий само по себе не задаёт направление или максимальную величину эффекта.',
    'genotype_reference.ploidy': 'Примеры приведены для двух копий гена. Чтение одной копии — гемизиготное или гаплоидное; это не диплоидная гомозигота.',
    'genotype_reference.catalogue': 'Аллели из сохранённого публичного каталога позиций',
    'genotype_reference.check_unknown': 'Дата проверки конкретной записи не сохранена; требуется сверка источника.',
    'genotype_reference.hypothetical': 'Условные описания из исследований для перечисленных генотипов; это не дополнительные чтения этого человека.',
    'genotype_reference.studies': 'Что означают изученные генотипы',
    'genotype_reference.scenario': 'Если генотип {genotype}',
    'meaning.association': 'Ваше чтение {genotype} содержит изученный аллель {allele}. Возможная особенность, на которую стоит обратить внимание: {summary}',
    'meaning.absent': 'Ваше чтение {genotype} не содержит аллель {allele}. В исследовании описана связь: {summary} Эта конкретная аллельная особенность не выявлена; её отсутствие не доказывает противоположного эффекта.',
    'finding.alleles_unresolved': 'Не удалось определить точные аллели',
    'finding.raw_genotype': 'Генотип в VCF: {value}',
    'web.clinvar.loaded_count': 'Показано {shown} из {total} находок.',
    'web.clinvar.show_all': 'Показать остальные находки',
    "web.gene_card.no_call": "Нет чтения",
    "store.source_patient_conflict": "Этот источник связан с другим пациентом. Выберите файл или папку текущего пациента.",
    "meaning.personal": 'Что это может означать для вас',
    "meaning.study": 'Что показало исследование',
    "meaning.reference": 'Справка о варианте',
    'prs.applicability.no_evaluation': 'В проверенном каталоге нет записи об оценке этой модели.',
    'prs.applicability.evaluation_ancestry_unknown': 'Записи об оценке есть, но происхождение участников описано недостаточно.',
    'prs.applicability.eval.overlap': 'Оценка в группе {groups}; пересечение с разработкой модели может завышать качество.',
    'prs.applicability.eval.ancestry_incomplete': 'Оценка с неполными сведениями о происхождении: {groups}.',
    'prs.applicability.group.ASN': 'Азиатское происхождение без уточнения',
    'prs.applicability.group.NR': 'Не указано',
    'prs.applicability.group.OTH': 'Другое происхождение',
    'tool.sch_mitochondria.param.cancel': 'Запросить остановку текущего анализа; сохранить прежний результат.',
    'mt.annotation_stale': 'Локальная база ClinVar изменилась. Обновите аннотации по сохранённым вариантам.',
    'mt.annotation_refresh': 'Обновить аннотации ClinVar',
    'mt.annotation_confirm': 'Обновить аннотации сохранённых вариантов по локальной базе ClinVar?',
    'mt.status.annotation_failed': 'Не удалось проверить локальную базу ClinVar. Прежний отчёт сохранён.',
    'mt.status.annotations_updated': 'Аннотации ClinVar обновлены по сохранённым вариантам.',
    'prs.applicability.independence.reported_independent': 'В источнике указана независимая выборка',
    'prs.applicability.independence.heldout': 'Внутренняя проверка на отложенной выборке',
    'prs.applicability.independence.overlap_possible': 'Возможно пересечение с обучающей выборкой',
    'prs.applicability.independence.not_established': 'Независимость от обучающей выборки не подтверждена',
    'mt.stage.saving': 'Проверяем исходные данные и сохраняем',
    'mt.stage.annotation': 'Сопоставляем локальные аннотации ClinVar',
    'mt.stage.lineage': 'Сопоставляем материнские линии',
    'mt.stage.reads': 'Проверяем доли вариантов и покрытие',
    'mt.stage.variants': 'Определяем митохондриальные варианты',
    'mt.stage.extract': 'Читаем митохондриальное выравнивание',
    'mt.stage.reference': 'Проверяем референс и исходные данные',
    'mt.cancelling': 'Останавливаем анализ…',
    'mt.cancel': 'Остановить анализ',
    'mt.status.cancelled': 'Анализ остановлен. Прежний сохранённый результат доступен.',
    'mt.status.busy': 'Для этого профиля уже выполняется анализ.',
    'mt.status.running': 'Выполняется митохондриальный анализ.',
    'radar.domain.mitochondria': 'Митохондрии',
    'system.context_score': 'Имеющиеся показатели рассматриваются по отдельности: валидированного общего балла здоровья или возраста митохондрий из них не получается.',
    'system.labs.context': 'Имеющиеся измерения: {measured}. Это клинический контекст, а не обязательный набор анализов.',
    'system.dynamics.context': 'Годовая динамика показана рядом с имеющимися измерениями.',
    'system.level.context': 'Клинический контекст',
    'web.status.context': 'Клинический контекст',
    'mt.system.title': 'Митохондрии и ваши данные здоровья',
    'mt.system.saved': 'Сохранённый анализ мтДНК доступен. Его варианты сопоставляются с имеющимися наблюдениями.',
    'mt.system.not_analyzed': 'Анализ мтДНК по BAM пока не сохранён. Имеющиеся лабораторные данные и сведения об образе жизни доступны.',
    'mt.system.open': 'Открыть чтение мтДНК и качество',
    'mt.system.open_system': 'Открыть Систему «Митохондрии»',
    'mt.system.limit': 'Доля варианта относится к ДНК исследованного образца, а не ко всему организму. Сочетание с анализами не устанавливает митохондриальную причину; нормальный результат остаётся нормальным.',
    'mt.system.anamnesis': 'Записанные отклики и проверенные заметки сохраняются как свидетельства. Неуказанный симптом или семейный анамнез не считаются отрицательным результатом.',
    'mt.system.context': 'Записанные сведения об образе жизни и откликах',
    'mt.system.readings': 'Сохранённых вариантов: {n}; материнская линия: {group}.',
    'mt.system.match.unconfirmed': 'Чтение или актуальность его источника не подтверждены. Справочное пояснение не устанавливает личную находку.',
    'mt.system.match.observations': 'Ниже приведены имеющиеся измерения. При врачебной оценке учитываются симптомы, время назначений и другие возможные причины изменений.',
    'mt.system.match.reference': 'Для варианта есть справочный контекст. Представленные здесь данные не устанавливают связанное с ним заболевание.',
    'mt.system.path.mtrnr1': 'MT-RNR1 и риск для слуха при аминогликозидах',
    'mt.system.meaning.mtrnr1': 'Для этого точного аллеля есть рекомендации по риску ототоксичности аминогликозидов. Подтверждённую находку учитывают при выборе препарата с учётом пути введения и экспозиции. Безопасный порог гетероплазмии не установлен. Это не указание отменять лечение.',
    'mt.system.path.mttl1': 'MT-TL1, обмен глюкозы и слух',
    'mt.system.meaning.mttl1': 'm.3243A>G может нарушать митохондриальный синтез белка; спектр проявлений включает диабет и снижение слуха. История гликемии и данные о бета-клетках помогают поставить вопрос врачу; учитываются также лечение, состав тела и распространённые метаболические причины. Один аллель не определяет синдром.',
    'mt.system.path.lhon': 'Варианты дыхательной цепи и зрительный нерв',
    'mt.system.meaning.lhon': 'Этот аллель связан с наследственной оптической нейропатией Лебера. Важны история зрения и офтальмологические заключения; записанное курение учитывают как контекст. Пенетрантность неполная, в том числе при гомоплазмии. Обычные нормальные анализы крови не исключают заболевание зрительного нерва.',
    'mt.system.path.mttk': 'MT-TK и нервно-мышечный контекст',
    'mt.system.meaning.mttk': 'm.8344A>G затрагивает митохондриальную транспортную РНК и связан со спектром MERRF. Неврологические находки и мышечные симптомы информативнее неспецифической усталости. КФК и ЛДГ служат контекстом; нормальная КФК не исключает митохондриальную миопатию.',
    'mt.system.path.mtatp6': 'MT-ATP6 и неврологические проявления',
    'mt.system.meaning.mtatp6': 'Этот аллель затрагивает АТФ-синтазу и связан со спектром NARP/Leigh. Значимы записанные нейропатия, атаксия и изменения сетчатки. Доля варианта сама по себе не устанавливает диагноз и не измеряет производство энергии.',

    "mt.bam_path": "Путь к локальному BAM",
    "mt.attach_bam": "Подключить BAM",
    "mt.review_candidate": "Для обсуждения с врачом",
    "tool.sch_mitochondria.title": "Анализ митохондриальной ДНК",
    "mt.clinvar.stars": "Проверка ClinVar {stars}★",
    'mt.title': 'Митохондрии',
    'mt.intro': 'Материнская линия, варианты митохондриальной ДНК и качество чтений, на которых они основаны.',
    'mt.status.ready': 'Индексированный BAM и инструменты анализа готовы.',
    'mt.status.analyzed': 'Митохондриальный анализ сохранён.',
    'mt.status.needs_bam': 'Подключите локальный BAM или CRAM. По обычному VCF нельзя установить доли аллелей и покрытие.',
    "mt.status.needs_index": "Для файла выравнивания нужен актуальный индекс BAI, CSI или CRAI.",
    "mt.status.needs_reference": "Для CRAM нужен индексированный референс FASTA, использованный при его создании.",
    'mt.status.needs_tools': 'Для анализа нужны локальные инструменты.',
    'mt.status.reference_mismatch': 'Не удалось подтвердить соответствие BAM митохондриальному референсу rCRS (NC_012920.1).',
    'mt.status.multiple_samples': 'В BAM указано несколько образцов. Подключите файл одного образца.',
    'mt.status.no_reads': 'В BAM нет митохондриальных чтений, прошедших заданные пороги качества.',
    'mt.status.tool_failed': 'Локальный инструмент завершился с ошибкой или превысил лимит времени. Ранее сохранённый результат доступен.',
    'mt.status.unreadable': 'Не удалось прочитать BAM, индекс или данные анализа.',
    'mt.status.source_changed': 'Исходные данные, метод или база аннотаций изменились. Проверьте доступное действие и подтвердите его снова.',
    'mt.missing': 'Требуется установить или добавить: {items}',
    'mt.stale': 'После сохранения изменились исходные данные, метод анализа или аннотации. Прежние значения сохранены.',
    'mt.lineage': 'Материнская линия',
    'mt.lineage_value': 'Расчётная гаплогруппа: {group}',
    'mt.lineage_unresolved': 'не определена',
    'mt.haplogroup.classified': 'Для сравнения с деревом использованы хорошо прочитанные позиции и их преобладающие аллели.',
    'mt.haplogroup.ambiguous': 'Несколько материнских линий совпали с данными одинаково хорошо.',
    'mt.haplogroup.insufficient_coverage': 'Для классификации недостаточно позиций с достаточной глубиной и ясно выраженным преобладающим аллелем.',
    'mt.quality': 'Качество чтения',
    'mt.quality_value': '{covered} из {total} позиций с глубиной ≥{minimum}×. Медианная глубина {median}×.',
    'mt.quality_detail': 'Самый длинный участок ниже порога глубины: {gap} оснований. Качество основания ≥{baseq}, качество выравнивания ≥{mapq}.',
    'mt.reference.md5': 'Контрольная сумма в заголовке BAM совпадает с митохондриальным референсом.',
    'mt.reference.length_and_assembly': 'Длина митохондриальной последовательности совпадает, ядерная сборка соответствует GRCh37 или GRCh38. Контрольная сумма митохондриального референса в BAM отсутствует.',
    'mt.variants': 'Наблюдаемые варианты',
    'mt.variant_column': 'Вариант',
    'mt.fraction_column': 'Доля аллеля',
    'mt.support_column': 'Поддержка чтениями',
    'mt.annotation_column': 'Оценка и ClinVar',
    'mt.strand_reads': '{alt} / {depth} · прямых {forward}, обратных {reverse}',
    'mt.variant.supported': 'Подтверждён обеими ориентациями чтений и алгоритмом поиска вариантов',
    'mt.variant.uncertain': 'Неуверенное чтение',
    'mt.variant.technical_indel': 'Кандидат на вставку или делецию по выравниванию',
    'mt.variant_none': 'В пригодных для оценки позициях нет вариантов, прошедших порог вывода.',
    'mt.variant_threshold': 'Основной порог вывода — {fraction}% при глубине ≥{depth}×. Некоторые сигналы ниже этого порога показаны как неуверенные, если их обнаружил алгоритм.',
    'mt.clinvar.matched_locally': 'Аннотации ClinVar взяты из локальной базы по точному совпадению аллеля.',
    'mt.clinvar.unavailable': 'Локальная база ClinVar не подключена.',
    'mt.clinvar.unverified': 'Не удалось подтвердить пригодность локальной базы ClinVar для сопоставления аллелей.',
    'mt.clinvar.date': 'Версия базы ClinVar: {date}',
    'mt.run': 'Анализировать BAM',
    'mt.running': 'Анализируем митохондриальные чтения. Это может занять несколько минут.',
    'mt.confirm': 'Проанализировать выбранный BAM локально и сохранить результат в этом профиле?',
    'mt.setup': 'Настройка локальных инструментов',
    'mt.setup_hint': 'Установите Java, samtools и дополнение genome для Scholion. На Windows для анализа нужна среда Linux с этими инструментами. В папке данных создайте mtDNA-tools с файлами mutserve.jar, haplogrep3.jar и распакованным деревом rCRS в папке tree/. Другую папку можно указать через SCHOLION_MTDNA_TOOLS.',
    'mt.meaning': 'Как читать результат',
    'mt.limit.lineage': 'Гаплогруппа описывает происхождение по материнской линии. По ней нельзя оценить здоровье или риск заболеваний.',
    'mt.limit.fraction': 'Доля рассчитана по чтениям этого образца. Доля митохондриальной ДНК с вариантом может различаться между тканями и меняться со временем.',
    'mt.limit.clinical': 'При оценке возможной находки для здоровья учитывайте точный аллель, качество и долю чтений, ткань и клиническую картину. Для диагноза одной аннотации недостаточно.',
    'mt.limit.scope': 'Анализ охватывает короткие изменения в чтениях достаточного качества. Он не исключает варианты ниже порогов, не отличает все ядерные копии митохондриальных последовательностей и не оценивает крупные делеции или число копий митохондриальной ДНК.',
    'tool.sch_mitochondria.description': 'Читает сохранённый митохондриальный анализ или показывает требования к BAM. Запускает и сохраняет анализ только с confirm=true после явного согласия. Отдельно показывает материнскую линию, доли вариантов, качество чтения и аннотации ClinVar.',
    'tool.sch_mitochondria.param.confirm': 'true только после явного согласия запустить и сохранить митохондриальный анализ BAM',

    'web.visit.drug': 'Препарат или добавка',
    'web.visit.dose': 'Записанная доза',
    'web.visit.since': 'Начало курса',

    'web.phenotype.period_scope': 'Период таблицы ниже',
    'web.phenotype.period_help': 'Меняет период наблюдений в таблице фенотипа. В выводах по системам сохраняются сравнения за год, квартал и месяц.',
    'web.period.365': 'Год',
    'web.period.90': 'Квартал',
    'web.period.30': 'Месяц',
    'web.goal.charts_open': 'Открыть подробные графики',
    'web.insight.loading': 'Сопоставляем измерения, назначения и генетику…',
    'web.visit.conclusion': 'Вывод',
    'web.visit.support': 'Что его поддерживает',
    'web.visit.agenda': 'Обсуждение по системам',
    'web.visit.rx_section': 'Действующая схема',
    'web.visit.questions_section': 'Что решить вместе с врачом',
    'web.body.systems_h': 'Системы организма',

    'insight.context.system_match': '{system}: генетика и результаты анализов',
    'insight.context.note': 'Запись профиля, проверенная {date}: {text}',
    'insight.context.coincides': 'За период лабораторных наблюдений также изменился показатель «{name}»: {before} → {after} {unit} ({start}–{end}). Совпадение по времени не устанавливает причину этих изменений.',
    'insight.kind.genetic_phenotype': '{name}: генетическая связь и результат анализа',
    'insight.context.concordant': '{gene} {rsid} (Scholion {level}): «{marker}»: {value} {unit} ({date}), вне референса в направлении, связанном с этим вариантом. Это согласуется с предрасположенностью, но не устанавливает причину.',
    'insight.context.within': '{gene} {rsid} (Scholion {level}): «{marker}»: {value} {unit} ({date}), в пределах записанного референса. Предрасположенность не означает обязательного отклонения.',
    'insight.context.different_direction': '{gene} {rsid} (Scholion {level}): «{marker}»: {value} {unit} ({date}); отклонение направлено иначе, чем описанная связь. Этот вариант не объясняет такой результат.',
    'insight.context.question': 'Меняет ли сочетание измеренного отклонения, генетической связи, текущего лечения и известных факторов образа жизни план поддержки системы «{system}»?',
    'insight.context.notice': 'Генетика описывает фоновую предрасположенность. Даты лечения и наблюдения об образе жизни рассматриваются вместе с ней; сами по себе они не устанавливают причину изменений и не служат основанием для дополнительных анализов.',
    'insight.context.title': 'Генетика и образ жизни',
    'insight.context.lifestyle': 'Известные данные об образе жизни',
    'insight.context.lifestyle_value': '{name}: {value} {unit} · {date} · {source}',
    'insight.window.365': 'Год · долгосрочно',
    'insight.window.90': 'Квартал · формируется',
    'insight.window.30': 'Месяц · формируется',
    'insight.window_direction': '{window}: {direction}',
    'insight.arrow.up': 'рост',
    'insight.arrow.down': 'снижение',
    'insight.forming_short': 'Формируется недавнее направление изменений.',
    'insight.chart.range': 'Записанные границы',
    'insight.chart.readings': 'Измерений: {n} · {unit}',
    'insight.latest_within': 'Последнее измерение в пределах записанного диапазона.',
    'insight.one_reading': 'Одно записанное измерение',
    'insight.no_readings': '—',

    'insight.long_direction.up': 'направление роста за год',
    'insight.long_direction.down': 'направление снижения за год',
    'insight.latest_outside': 'Последнее значение остаётся за записанными границами.',

    'visit.full_print': 'Печатать все подробности',
    'insight.forming': 'Формируется долгосрочное направление изменений.',
    'insight.system.reported': 'наблюдения пациента',
    'insight.kind.reported_response': 'Наблюдения пациента: {name}',
    'response.title': 'Записать изменение самочувствия',
    'response.help': 'Запишите своими словами, что изменилось в симптомах, повседневной активности или переносимости. Измерения для такой записи не нужны.',
    'response.invalid': 'Укажите прошедшую или текущую дату, систему, вид изменения, направление и своё описание.',
    'response.system': 'Система организма',
    'response.medication': 'Назначение, если связано (название из списка)',
    'response.aspect': 'Что изменилось',
    'response.change': 'Ваше наблюдение',
    'response.note': 'Опишите, что вы заметили',
    'response.aspect.symptom': 'симптомы',
    'response.aspect.function': 'повседневная активность',
    'response.aspect.tolerability': 'переносимость',
    'response.change.better': 'лучше',
    'response.change.worse': 'хуже',
    'response.change.unchanged': 'изменений не замечено',
    'response.change.mixed': 'разнонаправленные изменения',
    'response.report': 'Со слов пациента, {date}: {aspect} — {change}. «{note}»',
    'response.during': 'Записано во время курса {drug}. Это не устанавливает эффект лечения.',
    'response.linked': 'Пациент связал наблюдение с {drug}; сроки приёма не подтверждены.',
    'response.divergent': 'Самочувствие и направление лабораторных изменений расходятся — стоит разобрать их вместе.',
    'response.question': 'Как соотносятся наблюдения по системе «{system}», измерения и переносимость назначений?',
    'tool.sch_focus_log.param.response_system': 'Ключ системы, явно выбранной человеком; записывайте его наблюдение, не делайте вывод об эффекте.',
    'tool.sch_focus_log.param.response_medication': 'Необязательное название назначения, с которым человек связывает наблюдение.',
    'tool.sch_focus_log.param.response_aspect': 'symptom, function или tolerability — по словам человека.',
    'tool.sch_focus_log.param.response_change': 'better, worse, unchanged или mixed — по словам человека. Сохраните его точные слова в note.',

    'insight.change_neutral': '{name}: {direction}. Медианы периодов: {before} → {after} {unit}.',
    'insight.rx.system_temporal_only': '{drug}: после записанного начала курса показатели этой системы изменились. Связь с действием препарата не установлена.',
    'insight.rx.no_marker': '{drug}: для этого курса не записан показатель контроля; результат лечения пока не оценён.',
    'insight.basis.category': 'Желательный диапазон по бланку лаборатории',
    'insight.basis.consensus': 'По всем указанным диапазонам ({basis})',
    'insight.direction.reason.measurement_unverified': 'Одно или несколько измерений ещё не сверены с бланком либо несопоставимы.',
    'insight.direction.reason.no_target': 'Для части измерений нет подтверждённой цели или сопоставимого референсного диапазона.',
    'insight.direction.reason.reference_changed': 'Записанные диапазоны дают разные оценки направления изменения.',
    'insight.direction.reason.category_unsupported': 'По категориям лаборатории нельзя установить единый сопоставимый желательный диапазон.',
    'insight.direction.reason.unit_conflict': 'Цель и показатель записаны в разных единицах.',
    'insight.direction.reason.invalid_bounds': 'Записанные границы неполны или противоречат друг другу.',
    'insight.direction.reason.overlapping_ranges': 'Результаты до и после начала курса перекрываются. Отдельное изменение пока не установлено.',
    'insight.latest_above': 'Последнее измерение всё ещё выше записанного диапазона.',
    'insight.latest_below': 'Последнее измерение всё ещё ниже записанного диапазона.',
    'insight.basis.target': 'Записанная цель',
    'insight.basis.reference': 'Лабораторный диапазон',
    'insight.basis.unknown': 'направление не оценено',
    'insight.direction.toward.reference': 'Приближение к референсному диапазону лаборатории',
    'insight.direction.away.reference': 'Удаление от референсного диапазона лаборатории',
    'insight.direction.toward.category': 'Приближение к желательному диапазону по бланку лаборатории',
    'insight.direction.away.category': 'Удаление от желательного диапазона по бланку лаборатории',
    'insight.direction.toward.target': 'Приближение к цели, записанной врачом',
    'insight.direction.away.target': 'Удаление от цели, записанной врачом',
    'insight.direction.toward': '{basis}: приближение к диапазону',
    'insight.direction.away': '{basis}: удаление от диапазона',
    'insight.direction.within': '{basis}: медианы обоих периодов в пределах границ',
    'insight.direction.unchanged': '{basis}: расстояние до границ не изменилось',
    'insight.direction.unclassified': 'изменение есть; его положительное или отрицательное значение не установлено',
    'insight.change_line': '{name}: {direction}. Медианы периодов: {before} → {after} {unit}. {meaning}.',
    'insight.latest_reversal': 'Последнее измерение вновь удаляется от цели или диапазона.',
    'insight.system.mixed': 'разнонаправленная динамика',
    'insight.system.toward': 'приближение к целям или диапазонам',
    'insight.system.away': 'удаление от целей или диапазонов',
    'insight.system.observed': 'динамика измерений',
    'insight.rx.no_start': '{drug}: дата начала приёма не записана — сравнить результат до и после нельзя.',
    'insight.rx.no_baseline': '{drug}: для оценки ответа недостаточно сопоставимых измерений контролируемых показателей до начала и во время приёма.',
    'insight.rx.temporal_only': '{drug}: есть измерения до начала и во время приёма. Изменения могут иметь и другие причины.',
    'insight.rx_pair': '{name}, до → во время приёма: {before} → {after} {unit}; {meaning}.',
    'insight.question.mixed': '{system}: какие из разнонаправленных изменений важны для цели лечения и что нужно проверить?',
    'insight.question.toward': '{system}: соответствует ли приближение к цели или диапазону ожидаемому ответу на лечение?',
    'insight.question.away': '{system}: чем можно объяснить удаление от цели или диапазона и как это проверить?',
    'insight.question.observed': '{system}: имеют ли эти изменения значение для текущей цели лечения?',
    'insight.question.treatment': 'По какому показателю, цели и сроку контроля оценивать результат текущих назначений?',
    'visit.questions': 'Вопросы к этому приёму',
    'visit.year': 'Обзор по системам · последние 12 месяцев',
    'visit.rx_history': 'Завершённые и приостановленные курсы',
    'visit.summary_heading': 'Краткая справка к приёму',
    'visit.summary_counts': 'Тем для обсуждения по системам: {systems}. Текущих назначений: {medications}. Просроченных записанных проверок: {controls}.',
    'insight.annual_scope': 'Год — долгосрочное направление. Квартал и месяц — формирующиеся изменения при наличии сопоставимых измерений.',
    'insight.more_evidence': 'Все выводы и основания',

    'insight.latest_observation': 'Последнее значение в этом ряду: {value} {unit} ({date}).',
    'insight.treatment_context_ended': 'Завершённый курс в этот период: {name}, {start} — {end}.',
    'insight.period_dates': 'Ранние измерения: {a}; поздние измерения: {b}.',
    'insight.treatment_context': "Записанное лечение в этот период: {name}, {start} — {end}.",
    'insight.ongoing': "действует",
    'insight.repeated_fold': "Повторные отклонения ({n})",
    'insight.period_shift_summary_means': "{name}: ранний → поздний период, медиана месячных средних: {before} → {after} {unit}; месяцев: {n}, {start} — {end}.",

    'insight.panel_changes': "Изменения во времени · {name}",
    'insight.panel_repeated': "Повторные находки · {name}",
    'insight.kind.period_shift': '{name}: поздние измерения отличаются от ранних',
    'insight.period_shift_summary': "{name}: ранние → поздние измерения, медиана: {before} → {after} {unit}; измерений: {n}, {start} — {end}.",
    'insight.repeated_summary': "{name}: вне интервала в заборах {start} и {end}.",
    'insight.limit.descriptive_periods': 'Описательное сравнение измерений за указанный период; оно не устанавливает клиническую значимость или эффект назначения.',
    'insight.observations': "Все отдельные наблюдения ({n})",
    'insight.highlights_empty': "Пока нет подтверждённых выводов по динамике или сочетанию фактов. Отдельные результаты доступны ниже и в анализах.",
    'insight.panel_open': "Сопоставить данные панели",
    'insight.period_ranges': "Диапазон первой части: {a} ({na} измерений); второй: {b} ({nb} измерений).",
    'treatment.history_controls': "Контроль завершённых назначений",

    "tool.sch_insight_snapshot.title": 'История обзоров',
    'insight.coverage': '{date}: {n}/{days} дней · SD {sd}',
    'insight.mdd': 'Оценённая различимая разница: {value}',
    'insight.reading_unverified': 'Сохранённый генотип; чтение не подтверждено доступным источником.',
    'insight.method_unknown': 'Метод измерения не записан; сопоставимость нельзя проверить полностью.',
    'insight.period_observations': 'Записанные измерения',
    'insight.no_change_estimate': 'Доступные измерения не подтверждают различимое изменение.',

    'insight.kind.pgs_phenotype': '{name}: направление анализа совпадает с полигенной оценкой',
    'insight.delta': 'Наблюдаемое изменение',
    'insight.pgs': '{model}: P{value} внутри {population}',
    "tool.sch_overview.param.agenda_ids": 'ID пунктов ленты для повестки через запятую; без параметра — все текущие пункты.',
    'tool.sch_insight_snapshot.description': 'Показать изменения с прошлого локального разбора. Сохранить только по просьбе человека, передав отпечаток предпросмотра в confirm. Не создаёт измерения и не пересчитывает геном.',
    'tool.sch_insight_snapshot.param.confirm': 'Отпечаток предпросмотра; без него выполняется только чтение.',
    'tool.sch_overview.param.period': 'Период наблюдения: 30, 90 или 365 дней.',
    'insight.title': 'На что обратить внимание',
    'insight.empty': 'В доступных данных нет подтверждённых причин внимания.',
    'insight.details': 'Факты и источники',
    'insight.more': 'Показать все ({n})',
    'insight.period': 'Период наблюдения, дней: {n}',
    'insight.open': 'Открыть подробнее',
    'insight.kind.clinical_threshold': '{name}: пересечён клинический порог',
    'insight.kind.abnormal': '{name}: вне референсного интервала',
    'insight.kind.repeated_abnormal': '{name}: отклонение повторяется в разных заборах',
    'insight.kind.lab_change': '{name}: изменение превышает оценку разброса по истории',
    'insight.kind.goal_toward': '{name}: приближается к заданной цели',
    'insight.kind.goal_away': '{name}: удаляется от заданной цели',
    'insight.kind.prescription_genotype': '{name}: генотип имеет значение для назначения',
    'insight.kind.overdue_control': '{name}: срок запланированного контроля прошёл',
    'insight.kind.wearable_change': '{name}: различимое изменение между периодами наблюдения',
    'insight.kind.planned_test': '{name}',
    'insight.priority.0': 'Клиническое основание',
    'insight.priority.1': 'Согласованный контроль',
    'insight.priority.2': 'Измеренное отклонение',
    'insight.priority.3': 'Наблюдаемое изменение',
    'insight.priority.4': 'Предложение обследования',
    'insight.limit.own_history_variation': 'Разброс оценён по собственной истории и может включать реальные изменения.',
    'insight.limit.not_clinical_significance': 'Различимое изменение само по себе не устанавливает клинический эффект и его причину.',
    'insight.limit.independent_days_assumed': 'Оценка неопределённости предполагает независимость суточных наблюдений.',
    'insight.limit.nonoverlapping_median_intervals': 'Записанные интервалы для медиан не пересекаются.',
    'insight.save': 'Сохранить этот разбор',
    'insight.saved': 'Разбор сохранён локально.',
    'insight.changed': 'Данные изменились; просмотрите обновлённый результат перед сохранением.',
    'insight.history': 'Изменения с сохранённого разбора',
    'insight.no_history': 'Предыдущий разбор ещё не сохранён.',
    'insight.diff.new': 'Новое',
    'insight.diff.changed': 'Изменилось',
    'insight.diff.unchanged': 'Сохраняется',
    'insight.diff.resolved': 'Последнее сопоставимое измерение в референсе',
    'insight.diff.withdrawn': 'Прежняя интерпретация отозвана',
    'insight.diff.unavailable': 'Больше не подтверждается доступными актуальными данными',
    'insight.reason.data': 'Изменились исходные наблюдения',
    'insight.reason.rules': 'Изменилось правило или знание',
    'insight.reason.both': 'Изменились данные и правила',
    'insight.reason.date': 'Дата оценки сдвинула окно наблюдений',
    'insight.reason.unknown': 'Причину установить не удалось',
    'insight.agenda': 'Повестка приёма',
    'insight.select': 'Включить в повестку приёма',
    'insight.stat.mean': 'Среднее периода',
    'insight.stat.median': 'Медиана периода',
    'insight.comparison_unavailable': 'Сопоставимость не установлена',
    "labs.specimen_urine": "Моча",
    "labs.specimen_respiratory_swab": "Мазок из дыхательных путей",
    "labs.specimen_unknown": "Биоматериал не указан",
    "labs.method_pcr": "ПЦР",
    "labs.method_urinalysis": "Общий анализ мочи",

    "tool.sch_ingest_labs.param.force": "Перечитать ранее импортированные бланки после обновления распознавания. Правила различения методов и конфликтов сохраняются.",
    "ingest.observations_added": "Сохранено качественных/интервальных результатов: {n}.",
    "ingest.observation_conflict": "Разные результаты {key} на {date}: сохранён прежний; проверьте исходные бланки.",

    "labs.observations": "Качественные и интервальные результаты",
    "labs.observations_note": "Правила распознавания предварительные. Результат и референс перенесены с бланка; числовая динамика и клиническая оценка не вычисляются.",
    "labs.printed_reference": "Референс бланка",

    "web.system.route_not_established": "\u041d\u0435\u0442 \u043f\u043e\u0434\u0442\u0432\u0435\u0440\u0436\u0434\u0451\u043d\u043d\u043e\u0439 \u0433\u0435\u043d\u0435\u0442\u0438\u0447\u0435\u0441\u043a\u043e\u0439 \u0438\u043d\u0442\u0435\u0440\u043f\u0440\u0435\u0442\u0430\u0446\u0438\u0438 \u0434\u043b\u044f \u0432\u044b\u0431\u043e\u0440\u0430 \u043c\u0430\u0440\u0448\u0440\u0443\u0442\u0430 \u043a\u043e\u0440\u0440\u0435\u043a\u0446\u0438\u0438.",
    "web.system.route_support": "\u0418\u0441\u0442\u043e\u0447\u043d\u0438\u043a\u0438 \u0438 \u043f\u0440\u043e\u0432\u0435\u0440\u043a\u0430 \u0440\u0435\u0437\u0443\u043b\u044c\u0442\u0430\u0442\u0430",
    "web.system.med_no_class": "\u041a\u043b\u0430\u0441\u0441 \u043d\u0435 \u0440\u0430\u0441\u043f\u043e\u0437\u043d\u0430\u043d",
    "web.system.med_no_map": "\u041a\u043b\u0430\u0441\u0441 \u0440\u0430\u0441\u043f\u043e\u0437\u043d\u0430\u043d; \u0441\u0432\u044f\u0437\u044c \u0441 \u0441\u0438\u0441\u0442\u0435\u043c\u043e\u0439 \u043d\u0435 \u0443\u0441\u0442\u0430\u043d\u043e\u0432\u043b\u0435\u043d\u0430",
    "web.system.med_unplaced": "\u0421\u0432\u044f\u0437\u044c \u0441 \u0441\u0438\u0441\u0442\u0435\u043c\u043e\u0439 \u043d\u0435 \u0443\u0441\u0442\u0430\u043d\u043e\u0432\u043b\u0435\u043d\u0430 \u00b7 {n}",
    "web.system.med_class": "\u0420\u0430\u0441\u043f\u043e\u0437\u043d\u0430\u043d\u043d\u044b\u0439 \u043a\u043b\u0430\u0441\u0441",
    "web.system.med_dose": "\u0417\u0430\u043f\u0438\u0441\u0430\u043d\u043d\u0430\u044f \u0434\u043e\u0437\u0430 / \u0441\u0445\u0435\u043c\u0430",
    "web.system.med_name": "\u041d\u0430\u0437\u043d\u0430\u0447\u0435\u043d\u0438\u0435",
    "web.gen.col_confidence": "Доверие",
    "interpretation.automatic_count": "записей без достаточных доказательств для клинического вывода: {n}",
    "interpretation.automatic_held": "Доступные пояснения показаны с уровнем доверия.",
    "web.gen.context_reference": "Интерпретация каталога",
    "web.gen.context_lower": "Интерпретация с ограниченным доверием",
    "web.gen.context_details": "Подробнее и источники",
    "web.gen.context_notice": "Интерпретации отмечены уровнем доверия Scholion A–E. Буква открывает справочник, ген — его описание в панели. Уровень и ограничения помогают врачу оценить вывод.",
    "interpretation.summary": "Интерпретация · Scholion {level}: {text}",
    "interpretation.notice": "Это интерпретация каталога для имеющегося чтения с указанным уровнем доверия; она не устанавливает диагноз и не определяет лечение.",
    "interpretation.gaps": "Пробелы основания: {missing}. Учитывайте их при оценке интерпретации.",
    "web.gen.col_reading": "Чтение",
    "conclusion.withheld": "Основание автоматического вывода неполно: отсутствует {missing}. Результат чтения сохранён.",
    "conclusion.missing.source_identifier": "проверяемый источник или подходящий паспорт источника",
    "conclusion.missing.mechanism": "механизм",
    "conclusion.missing.evidence_level": "доказательность уровня A или B",
    "conclusion.missing.parent_basis": "основание основной интерпретации",
    "conclusion.subclaim.expect": "Ожидание по маркёру",
    "conclusion.subclaim.route": "Путь введения",
    "conclusion.subclaim.under_load": "Ответ на нагрузку",
    "conclusion.subclaim.next_step": "Предлагаемый следующий шаг",
    "conclusion.withheld_count": "строк с неполным основанием автоматического вывода: {n}; отсутствует требуемый источник или механизм",
    "conclusion.caution_level": "Интерпретации для назначения нет: уровень доказательности ниже B.",
    "conclusion.caution_header": "Генотип записан; интерпретация для назначения недоступна",
    "conclusion.caution_withheld_count": "Правил, связанных с генотипом, ниже B; показано только количество: {n}",
    "screen.why.conclusion_basis": "отсутствуют требуемые источники или механизмы",

    "treatment.title": "Лечение и измерения во времени",
    "treatment.invalid_start": "Дата начала должна быть записана как ГГГГ-ММ-ДД или ГГГГ-ММ.",
    "treatment.invalid_plan": "Для контроля нужны известный показатель, корректный интервал дней и источник плана. Ничего не сохранено.",
    "treatment.plan_hint": "Необязательный записанный контроль. Нужны все четыре поля; тот же показатель и начало интервала обновляют этот контроль, остальные сохраняются.",
    "treatment.marker": "Ключ показателя контроля",
    "treatment.from": "Допустимый забор с",
    "treatment.due": "Контроль до",
    "treatment.source": "Источник записанного плана",
    "treatment.scope": "Записанные события, не оценка ответа на лечение. Измерение после начала приёма не доказывает эффект.",
    "treatment.intake_start": "Начало приёма",
    "treatment.intake_start_missing": "Точная дата начала приёма не записана",
    "treatment.scheme_date": "Дата схемы назначения",
    "treatment.start": "Начало назначения",
    "treatment.undated": "Дата начала не записана или некорректна",
    "treatment.overdue": "Дата контроля прошла — подходящего забора в этом профиле нет",
    "treatment.control": "{name} · {marker} · план {start}–{due}",
    "treatment.plan_source": "Источник плана: {source}",
    "treatment.unresolved": "У текста контроля нет пригодного записанного интервала дат; срок не вычислялся.",
    "treatment.status.recorded": "Забор записан; клиническая оценка ещё нужна",
    "treatment.status.scheduled": "Запланирован",
    "treatment.status.inactive": "Назначение не действует",
    "treatment.status.overdue": "Дата контроля прошла; подходящего забора не записано",
    "treatment.status.unresolved": "План требует уточнения",

    # ── overview ─────────────────────────────────────────────────────────
    "overview.title": "**Обзор.**",
    "overview.counts": "показателей: {total}; актуальных отклонений: {abnormal}",
    "overview.stale_note": " (плюс {n} давних, ≥12 мес — не текущий статус)",
    "overview.high": "**Повышено ({n}):**",
    "overview.low": "**Понижено ({n}):**",
    "overview.suggestions": "**Предложения анализов и неразрешённые кандидаты:** позиций {n}",
    "overview.suggestions_priority": ", из них приоритетных {n}",
    "overview.genome": "**Геном:** {state}",
    "overview.genome_gaps": "; пробелы: {genes}",
    "overview.medications": "**Назначений в схеме:** {n}",
    "overview.lifestyle_watch": "**Образ жизни — внимание:** {items}",

    # ── общий словарь ────────────────────────────────────────────────────
    "genome.connected": "подключён",
    "genome.not_connected": "не подключён",
    "common.none": "нет",
    "common.no_data": "данных нет",

    # ── раскладка данных и внешнее хранилище ─────────────────────────────
    "layout.header": "Где лежат данные:",
    "layout.missing": "  ✗ {slot}: источник не подключён, ожидался {path}",
    "layout.external": "  ↗ {slot}: {path} (внешнее хранилище)",

    # ── первый запуск ────────────────────────────────────────────────────
    "init.empty_profile": "⚠ профиль пуст: {path}",
    "init.empty_hint_files": "  разложить файлы:  scholion init",
    "init.empty_hint_demo": "  посмотреть демо:  scholion init --demo",

    # ── общие суффиксы строки показателя ─────────────────────────────────
    "common.trend": "тренд {arrow}{pct}",
    "common.stale": "давнее",
    "near.upper": "верхней",
    "near.lower": "нижней",
    "near.at_edge": "у границы: {margin} % до {side} границы {bound}",
    "near.corridor": "{pct} % ширины коридора",
    "decision.sex_unknown_most_cautious": "пол не указан, поэтому для этого порога взята более чувствительная из двух опубликованных границ — порог действия ошибается в сторону вопроса, в отличие от референсного интервала",
    "decision.crossed": "порог пройден: {label} ({sign} {value})",
    "decision.not_reached": "порог действия {value} ({label}) — не достигнут",
    "decision.not_comparable": "порог действия {value} ({label}) — сравнить не удалось: значение не число, пройден ли порог — неизвестно",
    "decision.basis_gap": "Клиническая интерпретация порога удержана: отсутствует {parts}.",
    "conclusion.missing.clinical_scope": "поддержанная клиническая применимость",
    "conclusion.missing.reference_high": "применимая верхняя референсная граница",
    "decision.withheld": "граница из каталога {value}: {reason} Клинический вердикт по порогу и вывод о безопасности не установлены.",
    "decision.censored": "порог {value} ({label}): результат дан не точным числом или применимая верхняя граница недоступна; вывод о пересечении удержан",
    "decision.action_gap": "Предложение действий удержано: {reason}",
    "web.labs.fact_uncompared": "без поддержанного интервала сравнения",
    "web.labs.fact_threshold_unresolved": "клинические пороги не разрешены; безопасность не установлена",
    "web.decision.not_comparable": "порог действия {value} ({label}) — сравнить не удалось: значение не число, пройден ли порог — неизвестно",
    "labs.thresholds_not_comparable": "порогов действия, с которыми не удалось сравнить: {n}",
    "unresolved.labs_not_comparable": "Лабораторный контроль: {names} — значение не удалось сравнить с порогом действия, пройден ли он — неизвестно.",
    "tests.last_date_unreadable": "дату последнего измерения прочитать не удалось («{date}») — не считается недавно сданным",
    "web.tests.last_date_unreadable": "дату последнего измерения прочитать не удалось («{date}») — не считается недавно сданным",
    "overview.lifestyle_unread": "**Образ жизни:** данные носимых устройств прочитать не удалось ({reason}) — здесь о них ничего не сказано.",
    "drug.not_checked_unreachable": "«{drug}» нет в собственной базе сборки, а международное название посмотреть не удалось: запрос к RxNorm остался без ответа (сбой сети или сервиса). Про этот препарат не установлено ничего — ни в ту, ни в другую сторону; попробуйте позже.",
    "interactions.not_checked_unreachable": "Препарата нет в локальной базе, а международная база не ответила, поэтому класс и взаимодействия посмотреть не удалось. Ничего не установлено — ни в ту, ни в другую сторону; попробуйте позже.",

    # ── коридоры нормы рядом со значением ────────────────────────────────
    "ref.sex_unknown": "⚠ этот интервал зависит от пола, а в профиле пол не задан — коридор может быть не тот (`scholion profile --sex …`)",
    "ref.age_other_no_range": "(нет коридора: записанный интервал относится к другой возрастной полосе — применим диапазон, напечатанный на вашем бланке)",
    "ref.age_unknown_no_range": "(нет коридора: записанный интервал относится к одной возрастной полосе, а возраст в профиле не задан — `scholion profile --birth-year …` или диапазон с вашего бланка)",
    "ref.origin_profile": "(диапазон, записанный у маркёра, — на бланке этого забора не напечатан)",
    "labs.corridors_differ": "референсный интервал менялся между заборами ({spans}): значения сравнимы, флаги — нет",
    "ref.sex_unreviewed_no_range": "(нет коридора: записанный интервал не проверен, к кому он относится — применим диапазон, напечатанный на вашем бланке)",
    "ref.sex_not_applicable": "(тест существует только для мужского пола — значение показано; интервал не применим)",
    "ref.age_unbanded_no_range": "(нет коридора: лаборатории делят этот интервал по возрасту, а полоса записанного неизвестна — применим диапазон, напечатанный на вашем бланке)",
    "ref.sex_other_no_range": "· интервал не показан: коридор в справочнике снят с бланков человека другого пола, а одолженный через эту границу коридор даёт вердикт — и неверный",
    "ref.sex_unknown_no_range": "· интервал не показан: у этого показателя он зависит от пола, а пол в профиле не задан — коридор здесь был бы догадкой",
    "profile.recorded": "записано: {fields}",
    "markers.none_local": "локальных записей показателей пока нет",
    "markers.local_header": "Предложения и локальные записи показателей — {n}. Запись `proposed` читается и показывается, но утверждений о норме не делает; `confirmed` означает, что за неё поручился человек.",
    "markers.local_footer": "файл: {path} — одна строка JSON на запись, проверяется глазами и уезжает наверх",
    "markers.entry_status": "{key}: {status}",
    "markers.need_marker_and_unit": "нужны и ключ показателя, и единица так, как она напечатана",
    "markers.need_factor_or_reason": "предложите либо коэффициент пересчёта, либо причину, по которой эта форма не пересчитывается",
    "markers.need_pattern": "нужен шаблон",
    "markers.need_example": "пример строки обязателен: шаблон без строки, которая его породила, нельзя ни проверить, ни закрепить регрессионным тестом",
    "markers.bad_rule_kind": "{kind} — не вид правила; используйте `alien` (строка чужая) или `label` (строка ЯВЛЯЕТСЯ помеченной строкой)",
    "markers.bad_pattern": "это не корректное регулярное выражение: {why}",
    "markers.unit_proposed_not_applied": "Для этой единицы есть предложенный пересчёт, и он НЕ применён: неподтверждённый коэффициент менял бы само число, а не только коридор. Подтвердите командой `scholion marker --confirm '{key}'` и повторите импорт.",
    "markers.overlay_unreadable": "Локальный файл маркеров не читается ({where}). Поверх него ничего не записано: исправьте или переместите его — предложения, единицы и правила в нём сохранены.",
    "markers.need_key": "нужен канонический ключ (латиница, нижний регистр, подчёркивания)",
    "markers.need_names": "нужно хотя бы одно печатное название — именно оно опознаёт строку",
    "markers.already_shipped": "{key} уже есть в поставляемом словаре; локальная запись никогда не перекрывает проверенную",
    "markers.no_such_proposal": "локальной записи {key} нет",
    "markers.proposed_no_flag": "прочитано по предложенному правилу, ещё не подтверждено — значение сохранено, утверждений о норме не делается (`scholion marker --confirm {key}`)",
    "ref.range": "норма {low}–{high}",
    "ref.max": "норма <{high}",
    "ref.min": "норма >{low}",

    # ── сверка препарата с геном ─────────────────────────────────────────
    "drug.reference": "Справка: {url}",
    "drug.headline": "**{drug}** → ген **{gene}** ({drug_class}) — уровень: **{level}**",
    "drug.why_gene": "Почему ген важен: {text}",
    "drug.cpic_header": "CPIC, дословно — {phenotype}, сила рекомендации: {classification} (текст на языке источника):",
    "drug.co_phenotype": "Также {gene}: {phenotype} — {label}",
    "drug.guidance.context": "Чтения генов сохранены, но имеющаяся лекарственная таблица к этим входным данным неприменима.",
    "drug.guidance.quote_identity": "Цитата не совпадает с независимо зафиксированным основанием её текста и контекста; она не показывается и не заменяется другой лекарственной таблицей.",
    "drug.guidance.quote_withheld": "Цитата CPIC не показана: {reason}",
    "drug.guidance.claim_text": "В имеющейся строке нет пригодной клинической формулировки; её сохранённый уровень не является оценкой пациента.",
    "drug.guidance.indication_unheld": "Применимость имеющейся лекарственной таблицы зависит от показания и контекста лечения. Одно название препарата их не устанавливает; рекомендация дозы или замены из неё не следует. Подходящую таблицу нужно обсудить с назначившим врачом.",
    "drug.driven_by": "Осторожность выше определяется геном {gene} (более тяжёлым из генов для этого препарата).",
    "drug.phenotype": "Фенотип пациента: **{phenotype}** — {label}",
    "drug.discuss": "**Что обсудить с врачом:** {text}",
    "drug.markers_header": "Маркеры пациента по гену:",
    "drug.marker_computed": "копий варианта: {copies}, функция: {function}",

    # ── один локус в геноме ──────────────────────────────────────────────
    "gene.unresolved_no_annotation": "Ген {gene} не удалось привести к координатам: локальной аннотации Ensembl на этой машине не нашлось, живой справочник не ответил. Это пробел поиска, а не утверждение о геноме. Искали в папках:",
    "gene.assembly_mismatch": "Координаты {gene} — {coords}, а этот файл вызван против {file}: те же числа там указывают на другие основания, поэтому область не читается, а не читается не в том месте.",
    "gene.unresolved_not_in_annotation": "Гена {gene} нет в прочитанной аннотации, а живой справочник не ответил. Либо символ записан там иначе (синоним или прежнее имя), либо файл его не покрывает. Прочитано:",
    "gene.unresolved": "Ген {gene} не удалось привести к координатам: локальной аннотации Ensembl на этой машине не нашлось, живой справочник не ответил. Это пробел поиска, а не утверждение о геноме.",
    "gene.not_computed": "не посчитано",
    "gene.kind.synonymous": "синонимичная",
    "gene.kind.missense": "миссенс",
    "gene.kind.nonsense": "нонсенс (появился стоп-кодон)",
    "gene.kind.start_lost": "потерян стартовый кодон",
    "gene.kind.stop_lost": "потерян стоп-кодон",
    "gene.kind.not_coding": "вне кодирующей последовательности",
    "gene.kind.not_substitution": "вставка или делеция — последствие здесь не считается",
    "gene.kind.reference_mismatch": "референс расходится с файлом — не посчитано",
    "gene.kind.error": "посчитать не удалось",
    "gene.reader_failed": "{gene} найден в аннотации, и файл подключён, но чтение области не удалось ({detail}). Ничего не прочитано, поэтому ничего и не посчитано: это не «в гене нет вариантов». Проверьте, что индекс лежит рядом с файлом и соответствует ему (`tabix -p vcf` его пересоздаст), и спросите снова.",
    "gene.no_cds": "аннотация не знает кодирующих экзонов для {gene} — отделить кодирующие варианты от остального интервала нечем",
    "gene.no_reference": "референсной последовательности на этой машине нет, поэтому влияние вариантов на белок не посчитано",
    "gene.reference_contig": "в референсе нет контига {chrom}",
    "gene.coverage_no_bam": "выравнивания (BAM) на этой машине нет, поэтому «такого варианта нет» нечем подкрепить: неизвестно, какая часть участка прочитана",
    "gene.coverage_contig": "в выравнивании нет контига {chrom} ни в одном из написаний его имени",
    "gene.blind_cnv": "короткие чтения не вызывают крупных делеций и дупликаций целых экзонов — для части генов это заметная доля патогенных аллелей",
    "gene.blind_noncoding": "глубоко интронные и регуляторные варианты лежат внутри интервала, но здесь не интерпретируются",
    "gene.header": "**{gene}** — {chrom}:{start}–{end} ({strand}), {assembly}, транскрипт {transcript}",
    "gene.coords_from": "координаты: {source}",
    "gene.counts": "вариантов в гене: {total} · в кодирующей последовательности: {coding} · меняющих белок: {consequential}",
    "gene.whole": "ген целиком",
    "gene.cds": "кодирующая последовательность",
    "gene.coverage_line": "{what}: в среднем {mean}×, минимум {min}×, ≥10× на {pct10}% оснований, ≥20× на {pct20}%",
    "gene.coverage_not_computed": "для этого ответа оно не считалось, и причина здесь не "
                                  "названа — само по себе это и есть то, о чём стоит сообщить",
    "gene.coverage_missing": "покрытие не измерено — {why}",
    "gene.no_flagged": "отмеченных находок ClinVar внутри интервала нет. Это «ничего не отмечено», а не «ничего нет»: в таблице лежат находки, которые оставил шаг ClinVar.",
    "gene.flagged": "отмеченные находки ClinVar внутри интервала:",
    "gene.gaps": "**Не отвечено:**",
    "gene.blind": "**Чего это не видит:**",
    "gene.coding_none": "вариантов кодирующей последовательности нет.",
    "genome.unknown_gene": "Ген {gene} не найден в справочнике координат.",
    "genome.no_database": "полная геномная база ещё не подключена.",
    "genome.loci": "**{gene}** — локусы:",
    "genome.called": "вызван из VCF",
    "genome.assumed_ref": "референс (сайт не вариантный)",
    "genome.depth_unverified": "Прочитано по файлу; глубина прочтения не верифицирована — в строке её нет, и выравнивания, чтобы её измерить, здесь нет.",
    "genome.depth": "покрытие {value}",
    "genome.gene_at": 'ген **{gene}** ({assembly}{chrom}:{pos})',
    "genome.genotype": "генотип **{genotype}**",
    "genome.significance": "Клиническая значимость (ClinVar/Ensembl): {values}",
    "genome.consequence": "Последствие: {text}",
    "genome.resolved_by": "координата получена: {source}",
    "clinvar.gene_unresolved": "Координаты гена {gene} получить не удалось, поэтому "
                               "сопоставить с ним находки нельзя. Это пробел в справочнике "
                               "генов, а не утверждение о геноме: закрывается локальным "
                               "Ensembl GFF3 (SCHOLION_GENE_GFF3) или живым запросом к Ensembl.",
    "drug.not_checked_offline": "«{drug}» нет в собственной базе сборки, а международное "
                                "название посмотреть не удалось: сеть выключена "
                                "(SCHOLION_OFFLINE). Про этот препарат не установлено ничего "
                                "— ни в ту, ни в другую сторону.",
    "drug.no_pair_in_snapshot": "Препарат распознан, и пары «ген — препарат» для него нет в "
                                "копии руководств CPIC этой сборки (обновлена {date}). Это "
                                "утверждение о копии: либо руководства для этого препарата не "
                                "существует, либо оно есть и в сборку не попало — дата "
                                "показывает, что из этого стоит проверить.",
    "medications.in_pgx": "[фармакогенетика: {gene}]",
    "medications.pgx_unavailable": "[фармакогенетика: не проверено — база не прочиталась "
                                   "({reason})]",
    "medications.not_current": "[не текущее: {status}]",
    "medications.pgx_legend": "_Помеченные позиции — те, о которых эта сборка может сказать "
                              "что-то фармакогенетически. Остальные вне модели: не «не "
                              "проверены», а вне того, о чём генотип вообще высказывается._",
    "overview.build_ageing": "Эта сборка — {version}, выпущена {released}, то есть {ago} назад. "
                            "Возможно, вышла новее, и в ней починено то, на что вы смотрите: "
                            "`pip install -U scholion`.",
    "version.title": 'Scholion {version}',
    "version.released": 'выпущена {released} — {ago} назад',
    "version.last_used": 'данные последний раз работали с версией {version}',
    "version.not_recorded": 'версия, с которой данные работали последний раз, не записана — `scholion version --seen` запишет эту; `scholion version --since <ваша прежняя версия>` перечислит, что просят выпуски после неё',
    "version.since_head": 'После {since} новое приносят или действий просят {entries} журнала:',
    "version.nothing_since": 'После {since} ни один выпуск не просит ничего пересчитывать.',
    "version.run": 'выполнить {commands} — {condition}',
    "version.news": "новое: {news}",
    "version.by_hand": 'вручную — {condition}',
    "version.seen_hint": 'Когда прочитаете: `scholion version --seen`.',
    "version.how_to_update": 'Проверить, есть ли новая версия: `scholion version --check`. Обновить пакет pip: `pip install --upgrade scholion`; остальные поставки описаны в `scholion doc readme`, раздел «Updating».',
    "version.seen_done": 'записано: данные теперь работают с версией {version}',
    "version.seen_no_profile": 'нет профиля, рядом с которым записать версию — `scholion init` его создаст',
    "version.check_offline": 'Задан SCHOLION_OFFLINE=1, поэтому реестр не спрашивали. Снимите переменную, чтобы проверить.',
    "version.check_unreachable": 'Реестр не ответил; эта сборка — {installed}.',
    "version.check_newer": 'Опубликована более новая версия: {latest} (эта сборка — {installed}). Обновление: `pip install --upgrade scholion`, затем `scholion version`.',
    "version.check_current": 'Эта сборка — текущая опубликованная версия: {installed}.',
    "version.written_before_head": 'Файлы, записанные более ранней сборкой, которые более поздний выпуск просит пересобрать:',
    "version.written_before_row": '{file} — записан версией {engine}; просят выпуски {releases}: {commands}',
    "version.unstamped": 'Записаны до того, как файлы стали нести версию сборки, поэтому неизвестно, какой выпуск они опережают: {files}. `scholion version --since <версия, с которой обновились>` перечислит, что пересобрать.',
    "web.update.note": 'Scholion обновлён с {from} до {to}.',
    "web.update.pending": 'С тех пор новое приносят или действий просят {entries} журнала.',
    "web.update.nothing": 'С тех пор ни один выпуск не просит ничего пересчитывать.',
    "web.update.show": 'Что сделать',
    "web.update.seen": 'Понятно',
    "web.update.check": 'Проверить новую версию',
    "pgx.snapshot_unreadable": "не прочиталось ({reason})",
    "clinvar.truncated_for_gene": "Прочитано {read} находок из {of}, поэтому «в этом гене "
                                  "ничего» сказать нельзя: находка может быть за срезом.",
    "web.genome.nav_screen": "Скрининг по классу",
    "tool.sch_screen.description": "Скрининг по классу заболеваний — для человека, у которого нет назначения на руках: какие гены сборка держит по классу, какие из них прочитаны в этом профиле и по каким классам списка нет вовсе. Без класса перечисляет классы. Никогда не называет класс чистым, если часть его не прочитана.",
    "tool.sch_screen.param.disease_class": "класс заболеваний, на любом из двух языков (например «онкология» / «oncology»). Без него перечисляются классы, по которым сборка может ответить.",
    "tool.sch_system.description": "Одна система организма с радара карточкой: лаборатория сейчас и её движение, генетическая половина системы и сколько из неё прочитано, назначения, действующие на систему, цель, заданная врачом, что сдать и вопросы к врачу — следующий шаг в трёх корзинах, ни одна не пуста молча. Без ключа перечисляет системы. Никогда не называет систему чистой, пока часть её генетической половины не прочитана.",
    "tool.sch_system.param.key": "ключ системы: thyroid, lipids, cardio, glucose, inflammation, adrenals, gonads, growth, pancreas, liver, micronutrients, renal, immune, musculoskeletal, amino_acids, fitness. author_list — полный список, включая ожидающие/отклонённые позиции и мнения автора; register=clinician добавляет локальные чтения и отдельно помеченные значения из профиля, но не новые выводы. По умолчанию — справочник без генотипов пациента. Без ключа — список систем.",
    "tool.sch_system.param.register": "«patient» (по умолчанию) или «clinician»: одни факты в двух плотностях — регистр врача добавляет rsID, генотип, глубину, классификацию, отправителя и счётчики гейта. Вердикт один в обоих.",
    "tool.sch_sources.description": "ТОЛЬКО ЧТЕНИЕ: реестр внешних источников — зеркалируемые базы, загрузки конвейера и живые сервисы — и когда каждый последний раз был импортирован в эту сборку. Обновление — команда владельца, а не инструмент.",
    "tool.sch_array.description": "ТОЛЬКО ЧТЕНИЕ: отчёт по чиповому генотипированию — что файл с чипа может и не может ответить рядом с полным геномом и какие позиции каталога он на самом деле несёт.",
    "tool.sch_flag_rate.description": "ТОЛЬКО ЧТЕНИЕ: как часто флаги самой лаборатории и коридоры словаря расходятся на этом профиле — доля и маркёры, на которых они расходятся.",
    "tool.sch_lab_draw.description": "ПИШЕТ сказанное человеком: почему в один день два измерения одного маркёра и что стояло между ними — инфузия, доза, нагрузочная проба. Записывает причину дословно; значения не трогает.",
    "tool.sch_lab_draw.param.day": "день с двумя заборами, ГГГГ-ММ-ДД",
    "tool.sch_lab_draw.param.reason": "причина второго забора словами человека",
    "tool.sch_lab_draw.param.between": "что стояло между двумя заборами — инфузия, доза, проба — как описал человек",
    "tool.sch_marker_propose.description": "ПИШЕТ предложение, а не факт: лабораторный маркёр, которого словарь не знает, под ключом и с названиями, под которыми он встречается на бланках человека. Хранится как предложенный моделью и ни для чего не используется, пока человек не подтвердит его через `scholion marker --confirm`.",
    "tool.sch_marker_propose.param.key": "ключ маркёра, строчными с подчёркиваниями (например «lp_a»)",
    "tool.sch_marker_propose.param.names": "названия маркёра на бланках, через «;»",
    "tool.sch_marker_propose.param.unit": "единица, в которой бланки печатают значение",
    "tool.sch_marker_propose.param.names_en": "английские названия того же маркёра, через «;», если есть",
    "system.unknown_register": "нет такого регистра: «{register}» — регистры: {registers}",
    "ingest_labs.reason_invalid_section_date": "Некорректная дата раздела {date}: его измерения не датированы и не импортированы.",
    "selfcheck.unparsed_sections": "Не удалось проверить лабораторные разделы: {n}.",
    "reconcile.completeness_unknown": "Полнота данных не подтверждена для непроверенных разделов.",
    "ingest_labs.folder_not_named": "папка не названа — по умолчанию из текущего каталога ничего не читается; назовите папку с лабораторными бланками",
    "screen.title": "Скрининг по классу заболеваний",
    "screen.classes_header": "классы, по которым эта сборка может ответить",
    "screen.class_row": "{label} — генов: {count}, источник: {source}",
    "screen.named_header": "классы, названные и этой сборкой не удерживаемые",
    "screen.no_named": "ни одного класса сверх удерживаемых сборке не назвали — курируемый список пуст, и это утверждение о сборке",
    "screen.dropped": "списков классов без источника, не использовано: {n}",
    "screen.finding": "Обнаружены генетические находки для обсуждения с врачом: {genes} (вариантов: {n})",
    "screen.and_unread": "недостаточное или неизмеренное покрытие — {unread} из {total}",
    "screen.clear_measured": "По проверенному списку значимые находки не обнаружены. Подтверждено достаточное чтение всех {total} позиций списка.",
    "system.gen.state.file_only": "прочитано, глубина не измерена",
    "screen.and_depth_unmeasured": "и у {rows} глубина прочтения не измерена",
    "screen.clear_file_only": "ничего, о чём сообщают, не найдено по всем {total} строкам списка; у {depthless} из них ген прочитан файлом, а глубина прочтения не измерена",
    "screen.clear_partial": "По проверенному списку значимые находки не обнаружены. Недостаточное или неизмеренное покрытие — {unread} из {total}",
    "screen.unread_next": "что мешает прочитать остальное: {why}",
    "screen.unread.other": "{rows} по причинам, названным в самих строках",
    "screen.unread.clinvar": "{rows} не прошли разметку ClinVar — закрывает разметка файла по ClinVar",
    "screen.unread.no_row": "{rows} не имеют строки в файле генома — закрывает чтение этих позиций из выравнивания",
    "screen.unread.no_table": "{rows} без измеренной глубины прочтения — закрывает таблица покрытия по выравниванию",
    "screen.unread_all.thin": "недостаточно данных секвенирования для уверенной оценки",
    "screen.unread_thin_panel.one": "По {affected} из {n} записи генетической панели недостаточно данных секвенирования для уверенной оценки.",
    "screen.unread_thin_panel.few": "По {affected} из {n} записей генетической панели недостаточно данных секвенирования для уверенной оценки.",
    "screen.unread_thin_panel.many": "По {affected} из {n} записей генетической панели недостаточно данных секвенирования для уверенной оценки.",
    "screen.unread_all.no_table": "у всех них глубина прочтения не измерена — закрывает таблица покрытия по выравниванию",
    "screen.unread_all.no_row": "ни у одной нет строки в файле генома — закрывает чтение этих позиций из выравнивания",
    "screen.unread_all.clinvar": "до них не дошла разметка ClinVar — закрывает разметка файла по ClinVar",
    "screen.unread_all.other": "по причинам, названным в самих строках",
    "count.rows.one": "{n} строка",
    "count.rows.few": "{n} строки",
    "count.rows.many": "{n} строк",
    "screen.unread.build": "{rows} — не установлена сборка файла генома, закрывает указание сборки",
    "screen.unread_all.build": "ни у одной не установлена сборка файла генома — закрывает указание сборки",
    "screen.unread.thin": "{rows} с недостаточным покрытием для уверенной оценки",
    "screen.and_carriers": "записей о носительстве одной копии рецессивного варианта: {n}",
    "screen.not_determined": "по этому списку сборка ответить не может — {why}",
    "screen.why.not_ready": "геном на этом профиле не читается — см. статус генома",
    "screen.why.unavailable": "геном не удалось открыть — см. статус генома",
    "screen.why.empty_panel": "в этом каталоге нет записей для оценки; результат генетического анализа не установлен",
    "screen.why.no_panel": "генетического списка для этой системы в сборке нет — его никто не написал, и это утверждение о сборке, а не о человеке",
    "screen.why.no_genetic_half": "у этой системы нет генетической половины по замыслу: она строится из показателей носимых устройств",
    "screen.why.class_not_held": "списка генов по нему в сборке нет — ни опубликованного, ни курируемого; что есть, сказано в списке классов выше",
    "screen.why.scan_not_run": "экран на этом профиле не запускался — `scholion acmg-scan`",
    "screen.gene_row": "{gene} — {phenotype}, наследование {inheritance}",
    "screen.gene_unread": "в этом файле прочитан недостаточно",
    "screen.gene_findings": 'Вариантов в результате скрининга: {n}',
    "screen.scanned_on": "экран запускался {date}",
    "decision.rule_fires": "у сборки есть правило по этой паре, и прочтение выбирает строку, "
                           "отличную от нейтральной ({genes}) — какую именно, сказано ниже",
    "decision.rule_silent": "у сборки есть правило по этой паре ({genes}), и прочтение выбирает "
                            "нейтральную строку: здесь ничто выбора не меняет — это утверждение "
                            "о правиле, а не разрешение",
    "decision.no_rule": "сборка не дошла ни до одного правила, которое могло бы повлиять на "
                        "выбор — {why}",
    "decision.why.not_asked": "источник руководств не спрашивали; причина названа ниже",
    "decision.why.no_pair": "пары «ген — препарат» для него в этой сборке нет",
    "decision.why.guidance_unavailable": "применимой таблицы назначений для этого препарата и фенотипа в сборке нет",
    "decision.kind.mechanism": "участвует в обмене этого вещества, правила дозирования не следует",
    "decision.kind.asked_about": "клинических рекомендаций нет — здесь из него ничего не следует",
    "decision.kind.unassigned": "назван в списке; ни вид связи, ни что из него следует — ещё не написаны",
    "decision.not_written_yet": "назван в списке, и что из него следует — ещё не написано; "
                                "сама сборка это не дописывает",
    "decision.kind.no_variant": "назван в списке контекста, и вариантов в нём этой сборке "
                                "сообщить нечего",
    "decision.variant.variant_called": "и это не про этот файл: позиций с вызванным вариантом "
                                       "здесь {n}",
    "decision.variant.no_variant_called": "прочитано и совпало с референсом: {n}, из удерживаемых позиций {total}, глубина {depth} — это измеренное отсутствие находки, а не отсутствие измерения",
    "decision.variant.and_unread": "позиций без строки в этом файле, и ответа по ним нет: {n}",
    "decision.variant.not_read": "позиции, которые сборка держит по этому гену ({n}), в этом "
                                 "файле не прочитаны — это отсутствие измерения, а не находки",
    "decision.variant.no_positions": "позиций по этому гену эта сборка не держит, и сказать о "
                                     "вариантах в нём ей нечего — это утверждение о сборке, "
                                     "а не о человеке",
    "decision.source": "источник: {source}",
    "decision.no_context_list": "курируемого списка генов по этому назначению в сборке нет — это "
                                "утверждение о сборке, а не о геноме, и оно печатается потому, "
                                "что тишину на этом месте договаривает тот, кто отвечает",
    "decision.entries_without_source": "записей в списке контекста без источника, они не напечатаны: {n}",
    "decision.via_system": "{source} — через систему «{system}», на которую действует класс этого назначения",
    "decision.through_systems": "генетическая половина систем, на которые действует класс этого назначения: {systems}",
    "decision.system_reached": "достигнуто через систему «{system}»: генов в её генетической половине — {n}",
    "decision.system_not_composed": "достигнуто через систему «{system}», генетическая половина которой в этой сборке не составлена — из неё ничего не наследуется, и это утверждение о сборке",
    "decision.excluded_by_clinician": "гены, вычеркнутые врачом из унаследованного списка, с источником: {genes}",
    "genome.locus_no_basis": "по этой позиции у сборки нет прочтения: ни правила из "
                             "руководства, ни курируемого примечания. Генотип назван и не "
                             "истолкован",
    "genome.locus_pair_only": "{gene} — признанный фармакоген, и таблицы руководства по нему "
                              "в этой сборке нет: генотип назван и в решение не превращается",
    "gene.verdict": "что эта сборка решила про этот ген: {text}",
    "gene.verdict_source": "цитата из {source} — заключение без указания источника не печатается",
    "gene.coverage.low": "покрытие: прочитано {pct}% гена на 20× при типичных для этого "
                         "файла {median}% — уверенность в ответе по нему НИЗКАЯ, и «ничего "
                         "не найдено» здесь значит мало",
    "gene.coverage.fine": "покрытие: {pct}% на 20×, как и остальной файл (это не то же самое, "
                          "что «достаточно» — достаточность зависит от вопроса)",
    "gene.coverage.not_in_table": "покрытие: для этого гена не измерено — его нет среди генов "
                                  "таблицы ({n})",
    "gene.layers_header": "Что эта сборка знает про {gene}",
    "gene.layer.catalogue": "курируемые локусы: {count}",
    "gene.layer.catalogue_none": "курируемые локусы: нет — у этого гена нет каталожных позиций",
    "gene.layer.clinvar": "ClinVar: {count} в {chrom}:{start}–{end} ({source})",
    "gene.layer.clinvar_unresolved": "ClinVar: спросить нельзя — координаты гена не получены",
    "gene.layer.acmg_in": "панель ACMG SF: входит, {findings}",
    "gene.layer.acmg_out": "панель ACMG SF: не входит",
    "gene.layer.acmg_unread": "панель ACMG SF: входит, и панель сообщает, что ген не прочитан",
    "gene.layer.acmg_not_run": "панель ACMG SF: входит — и экран не запускался, так что "
                               "считать нечего; `scholion acmg-scan` даёт таблицу",
    "gene.layer.acmg_unavailable": "панель ACMG SF: спросить не удалось ({status})",
    "gene.layer.clinvar_not_run": "ClinVar: координаты гена известны, а скан не запускался — "
                                  "пока он не пройден, считать находки нечем",
    "gene.layer.clinvar_unavailable": "ClinVar: спросить не удалось ({status})",
    "gene.layer.coverage_no": "покрытие: не измерено — «ничего не найдено» значит «ничего в "
                              "прочитанной части»",
    "gene.coverage.unavailable": "покрытие: таблица не прочиталась ({reason}) — это не «не "
                                 "измерено»: измерение есть, и оно не открылось",
    "clinvar.gene_of_scanned": " (из {total} во всей таблице)",
    "count.findings.one": "{n} находка",
    "count.findings.few": "{n} находки",
    "count.findings.many": "{n} находок",
    "count.days.one": "{n} день",
    "count.days.few": "{n} дня",
    "count.days.many": "{n} дней",
    "genome.no_curated_reading": "Этой позиции нет в курируемом наборе проекта: генотип "
                                 "прочитан, клинического заключения по нему проект не "
                                 "даёт. Всё, что сказано о его значении, пришло откуда-то "
                                 "ещё — и должно это называть.",

    # ── блок ClinVar внутри отчёта по препарату ──────────────────────────
    "clinvar_block.header": "ClinVar по этому препарату:",
    "clinvar_block.via_gene": "ген {gene}",
    "clinvar_block.via_name": "по названию препарата",
    "clinvar_block.genotype": "генотип {genotype}",

    # ── второе мнение по новому назначению ───────────────────────────────
    "source.local": "база проекта",
    "source.none": "не распознан",
    "common.in_range": "в норме",
    "unresolved.pgx": "фенотип — не прочитано: {names}; полный VCF это закрывает",
    "unresolved.drug_not_classified": "класс препарата не определён, поэтому взаимодействия не проверялись",
    "unresolved.no_baseline": "текущих назначений нет — сравнивать не с чем",
    "unresolved.baseline_partial": "часть текущего списка не опознана и в сравнении не "
                                   "участвовала: {names}",
    "prescription.unresolved_h": "⚪ Не определено — и что это закроет:",
    "prescription.unresolved_gene": "{detail} ({gene})",
    "drug.phenotype_unmapped": "Результат по {gene} в профиле («{label}») — не тот фенотип, для которого написана рекомендация; нормой он не считается.",
    "drug.co_gene_not_determined": "Для этого препарата не определено: {genes} — доза следует за более тяжёлым из генов, поэтому успокаивающего ответа нет, пока ген не прочитан.",
    "drug.phenotype_not_determined": "Фенотип {gene} по вашим данным не определён — дальше общее правило, а не утверждение о вас.",
    "drug.no_guidance_for_phenotype": "В каталоге нет рекомендации для фенотипа {phenotype} гена {gene} по этому препарату. Это пробел в справочных данных, а не вывод о вас — вопрос к врачу.",
    "drug.guidance.drug_table_mismatch": "Имеющаяся таблица относится к {table}, а не к запрошенному препарату или классу. Сборка не может выдать применимую рекомендацию по назначению; недостающую таблицу для этого препарата следует обсудить с назначившим врачом.",
    "drug.guidance.joint_phenotype_unheld": "У обоих генов {genes} промежуточный фенотип. Имеющаяся таблица IM для одного гена не описывает это сочетание; рекомендация дозы из неё не следует. Недостающую совместную таблицу следует обсудить с назначившим врачом.",
    "basis.read": "Прочитано {read} из {total} маркеров модели.",
    "basis.missing": "Не прочитано: {names}.",
    "basis.obtainable": "Эти позиции есть в каталоге локусов: полный геном (VCF) из собственных ридов или прицельный фармакогенетический тест, который их покрывает, закроет этот пробел и превратит общее правило в утверждение об этом человеке.",
    "basis.not_in_catalogue": "В каталоге локусов их тоже нет — нужен лабораторный анализ.",
    "basis.not_called": "VCF подключён, но у {names} в нём нет строки — это либо референс, либо отсутствие покрытия, и по файлу их не различить. Собрать другой VCF ничего не изменит: эти позиции нужно прогенотипировать из выравненных чтений, и до тех пор они считаются непрочитанными.",
    "basis.not_modelled": "В каталоге проекта по этому гену есть {names}, и модель интерпретации это пока не использует — то есть даже полный VCF эту часть не закроет.",
    "phenotype.from_reported_diplotype": "по диплотипу {diplotype}, как его назвал {source} — сообщён, а не вызван по вашим ридам, и он старше оценки по тег-SNP по той же причине: назвавший его разрешил то, чего тег-SNP не разрешают",
    "phenotype.source_unnamed": "источник, не назвавший себя",
    "phenotype.from_called_diplotype": "по вызванному диплотипу {diplotype} (PyPGx/PharmCAT — с числом копий и фазой), что важнее оценки по tag-SNP",
    "phenotype.assumed": "{label} — ПРЕДПОЛАГАЕТСЯ, прочитаны не все маркеры",
    "prescription.title": "**Второе мнение: {drug}** — итог: **{overall}**",
    "prescription.class": "класс: {value}",
    "prescription.source": "источник: {value}",
    "prescription.genome_header": "Ваш геном:",
    "prescription.pgx_unchecked": "Фармакогенетика по CPIC НЕ проверялась — {why}. "
                                 "Это не то же самое, что «её у препарата нет».",
    "pgx_unchecked.offline": "сеть выключена (SCHOLION_OFFLINE)",
    "pgx_unchecked.unreachable": "база не ответила",
    "pgx_unchecked.not_identified": "препарат не опознан в RxNorm, спрашивать было нечем",
    "prescription.labs_no_rule": "Правила лабораторного контроля для этого класса ({classes}) "
                                 "в каталоге нет — это не то же самое, что «контроль не нужен».",
    "prescription.labs_class_unknown": "Класс препарата не определён, поэтому про лабораторный "
                                       "контроль сказать нечего.",
    "unresolved.pgx_source": "Фармакогенетика: CPIC не опрашивался — {why}.",
    "unresolved.labs_no_rule": "Лабораторный контроль: правила для класса {classes} в каталоге нет.",
    "prescription.no_pgx": "В справочнике CPIC от {date} не найдены рекомендации по дозе или эффекту этого препарата на основании генов.",
    "common.unknown_date": "без даты",
    "prescription.actionable": "важен",
    "prescription.gene_phenotype": "ваш фенотип **{phenotype}** — {label}",
    "prescription.tag_snps_only": "прочитанные здесь тег-SNP, сами по себе не дающие диплотип: {list}",
    "prescription.variants": "варианты: {list}",
    "prescription.labs_header": "Ваши анализы:",
    # ── red flags from the owner's own profile ───────────────────────────
    "prescription.genotype_h": "Назначение против прочитанного генотипа:",
    "prescription.genotype_line": "{drug} · {gene} {rsid}: {genotype} · уровень доказательности {level}",
    "prescription.safety_h": "Красный флаг из вашего профиля:",
    "prescription.safety_factor": "**Фактор:** {text}",
    "prescription.safety_why": "Почему это важно: {text}",
    "prescription.safety_pro": "Что говорит в пользу низкого риска: {text}",
    "prescription.safety_unknown": "Что неизвестно: {text}",
    "prescription.safety_action": "**Действие:** {text}",
    "prescription.safety_source": "Источник: {text}",

    "prescription.no_lab_control": "Специфического лабораторного контроля по классу не требуется.",
    "prescription.monitor": "Контролировать: {text}",
    "prescription.already_abnormal": "У вас уже отклонены: **{names}** — "
                                     "важно при этом препарате.",
    "prescription.threshold_crossed": "{name} {value} — пройден клинический порог действия "
                                      "{threshold} ({label}).",
    "prescription.source_ref": "источник: {source}",
    "prescription.near_edge": "В норме, но у границы коридора: **{names}** — "
                              "при этом препарате следить особенно.",
    "prescription.not_tested": "не записано в этом профиле",
    "monitoring.withheld": "Предложение мониторинга для {cls} не дано: {reason}",
    "monitoring.selection_withheld": "Предложение использовать {name} для мониторинга не дано: {reason}",
    "monitoring.observations": "Выбранные каталогом записи анализов ниже — наблюдения, а не проверенный план мониторинга.",
    "monitoring.selection_supported": "Предложение мониторинга для {name}",
    "monitoring.gaps": "Неподдержанные предложения мониторинга",
    "interactions.scope.estrogen_study": "Имеющееся исследование относится к менопаузальной терапии эстрогенами, а не к проверяемому контрацептиву; его эффект и сроки не переносятся на эту пару.",
    "interactions.scope.b12_study": "Имеющееся наблюдательное исследование относится к подавлению кислотности и дефициту B12, а не к пользе или вреду этой пары препарата и добавки; оно не устанавливает, что добавка исправляет эффект здесь.",
    "interactions.scope.iron_study": "Имеющееся исследование относится к одновременному приёму сульфата железа и левотироксина; каталог не установил этот конкретный контекст для своей формулировки.",
    "prescription.interactions_header": "Ваши назначения:",
    "prescription.interaction": "с **{meds}** — {effect} (механизм: {mechanism}).",
    "prescription.interaction_unassessed": "с **{meds}** — {effect}",
    "prescription.what_to_do": "Что делать: {text}",
    'prescription.excluded_from_check': 'В сверку не вошли: {names} — файл отмечает их как недействующие, и новый препарат с ними не сверяется. Если что-то из этого на самом деле принимается, это говорит статус в файле назначений.',
    'prescription.status_not_recorded': 'Учтены как действующие без записанного статуса: {names}. Статус у этих записей не записан; они участвуют в сверке, и это допущение, а не факт — `add-med --status` его записывает.',
    "prescription.no_interactions_partial": "Явных взаимодействий с опознанной частью текущего "
                                            "списка не найдено. НЕ сравнивалось, потому что класс "
                                            "не определён: {names}.",
    "prescription.no_interactions": "Явных взаимодействий с текущими назначениями не найдено.",
    "prescription.dose_header": "Дозовый и критический контекст:",
    "prescription.doses": "Дозы: нутрицевтическая {nutritional} · "
                          "фармакологическая {pharmacologic}.",
    "prescription.effect": "эффект: {text}",
    "prescription.by_dose": "по дозе: {text}",
    "prescription.not_measured": "{name}: не сдавали",
    "prescription.your_numbers": "ваши цифры: {items}",
    "prescription.forms": "Формы: {text}",
    "prescription.alternative": "альтернатива: **{name}**",
    "prescription.alt_melatonin": "мелатонин/сон",
    "prescription.alt_metabolic": "метаболика",
    "prescription.alt_caveat": "оговорка",

    # ── анализы ──────────────────────────────────────────────────────────
    "labs.header": "**Анализы:** {abnormal} из {total}",
    "labs.near_more": "ещё {n} у границы коридора",
    "labs.crossed": "клинических порогов действия пройдено: {n}",
    "labs.draw_context_saved": "записано для {day}: {context} — показателей, измеренных в тот день дважды: {n}",
    "labs.fasting_after_event": "⚠ пороги ниже предполагают пробу натощак; этот забор сделан после — {text} — поэтому пересечение здесь не означает названного состояния",
    "labs.condition_unknown": "⚠ это второй забор за день, а пороги ниже предполагают пробу натощак — пока не сказано, что было между замерами, считайте отмеченное пересечение неподтверждённым",
    "labs.same_day_repeat": "два замера {day}: {points} — это повтор, а не расхождение в данных",
    "labs.same_day_context": "между ними: {text}",
    "labs.same_day_ask": "почему в тот день сдавали дважды и что было между замерами — процедура, приём препарата, нагрузка? `scholion lab-draw --day <дата> --reason … --between …`",
    "labs.near_limit_is_flat": "«У границы» считается как плоские 10 % от предела для любого аналита. Это эвристика, а не reference change value: между заборами натрий меняется на доли процента, а CRP на десятки, поэтому зона для одних показателей слишком мягкая, для других слишком строгая.",
    "labs.below_own_scatter": "в пределах собственного разброса показателя: различимой его история показывала разницу лишь от {pct}%, посчитано по ней самой ({pairs} интервалов)",
    "labs.ref_from_reference_base": "интервал общий справочный, а не напечатанный на вашем бланке",
    "labs.printed_reference_table": "Шкала/условные строки бланка (не единый интервал нормы)",
    "labs.printed_grade": "Градация бланка: {grade} (подпись источника, не диагноз)",
    "labs.inventory.missing_unit": "У результата не указана единица измерения. Для сравнения нужна сверка с лабораторией.",
    "labs.inventory.registration": "Бланк указывает дату регистрации материала. Дата взятия отдельно не указана.",
    "labs.inventory.latest_issued": "Основной бланк по дате выдачи. Разные результаты сохранены отдельно.",
    "labs.inventory.latest_created": "Основной PDF по времени создания в день выдачи. Исправление результата не подтверждено.",
    "labs.inventory.earlier": "Более ранний бланк сохранён для сравнения.",
    "labs.inventory.unverified_draw": "Дата забора не подтверждена. По дате выдачи нельзя определить время забора.",
    "labs.inventory.secondary_summary": "Сводный отчёт. Для импорта измерений нужны первичные бланки.",
    "labs.inventory.details": "Проверка по документам и страницам",
    "labs.inventory.review": "Требуется сверка строки",
    "labs.inventory.page": "Разметка страницы не распознана",
    "labs.inventory.absent": "Нет записи на эту дату",
    "labs.inventory.conflict": "Противоречивые результаты",
    "labs.inventory.unassessed": "Проверены не все разделы",
    "labs.inventory": "До импорта · совпало {matched} · совпало без сверки материала {value_only} · в профиле отсутствует {unique_absent} уникальных записей ({absent} строк) · конфликтных строк {conflict} · сигналов для сверки {review} · неразобранных страниц {page} · пояснённых строк и сопоставленных ячеек {context} · файлов с непроверенными разделами {unassessed}. Повторных совпадений между источниками — {repeats}.",
    "ingest.unrecognised_rows": "{file} · уведомлений о подписях и разметке — {n}. Часть результатов уже может быть в профиле.",
    "ingest_labs.reason_mixed_forms": "Смешаны бланки крови и кала; разделите документ перед импортом. Из этого документа ничего не добавлено.",
    "ingest_labs.reason_stool_count_not_a_score": "Числовой подсчёт в кале нельзя записать в словесную шкалу баллов 0–4; проверьте исходный бланк. Из этого документа ничего не добавлено.",
    "labs.genome_link": "геном: {text}",
    "labs.owner_note": "заметка владельца: {text}",
    "count.abnormal.one": "{n} отклонение",
    "count.readings.one": "{n} измерение",
    "count.readings.few": "{n} измерения",
    "count.readings.many": "{n} измерений",
    "count.entries.one": "{n} запись",
    "count.entries.few": "{n} записи",
    "count.entries.many": "{n} записей",
    "count.steps.one": "{n} шаг",
    "count.steps.few": "{n} шага",
    "count.steps.many": "{n} шагов",
    "count.genes_more.one": "и ещё {n}",
    "count.genes_more.few": "и ещё {n}",
    "count.genes_more.many": "и ещё {n}",
    "count.variants.one": "{n} вариант",
    "count.variants.few": "{n} варианта",
    "count.variants.many": "{n} вариантов",
    "count.weeks.one": "{n} неделю",
    "count.weeks.few": "{n} недели",
    "count.weeks.many": "{n} недель",
    "count.positions.one": "{n} позиция",
    "count.positions.few": "{n} позиции",
    "count.positions.many": "{n} позиций",
    "count.chromosomes.one": "{n} хромосома",
    "count.chromosomes.few": "{n} хромосомы",
    "count.chromosomes.many": "{n} хромосом",
    "command.spelled_here": "На этой машине `scholion` не в PATH, поэтому команды выше набираются как `{prefix} …` — например, `{example}`. Другой путь: установить пакет так, чтобы его команда попала в PATH.",
    "recompute.title": "Что пересчитать для этой сборки",
    "recompute.since": "Ваши данные последний раз использовались с {since}; эта сборка — {installed}.",
    "recompute.since_unknown": "Данные не записали, с какой версией использовались, поэтому планируется только то, чего не хватает самим данным; `scholion recompute --since 0.4.8` строит план от названной версии. Эта сборка — {installed}.",
    "recompute.nothing": "Пересчитывать нечего: ни один выпуск с тех пор этого не просит, а файлы генома, которые читает эта сборка, актуальны.",
    "recompute.state.ready": "будет выполнено",
    "recompute.state.needs_input": "пока не может выполниться",
    "recompute.state.not_applicable": "не относится",
    "recompute.state.already_current": "уже сделано",
    "recompute.state.not_run_here": "выполните сами",
    "recompute.state.by_hand": "сделать вам",
    "recompute.step.by_hand": "Вручную — {condition}",
    "recompute.from_releases": "просит {versions}",
    "recompute.from_data": "этого не хватает файлам генома",
    "recompute.why.no_file": "нет файла {file}, который надо пересобрать",
    "recompute.why.written_by": "{file} записан сборкой {engine}, в которой это уже учтено",
    "recompute.why.no_folder": "папка бланков не названа; её называет `scholion set-folder {domain} <путь>`",
    "recompute.why.not_runnable": "эта команда отсюда не запускается",
    "recompute.why.no_vcf": "геном не подключён",
    "recompute.why.sites_current": "позиции каталога сняты для этого каталога",
    "recompute.why.sites_missing": "{positions} каталога ни разу не снимались с выравнивания, поэтому каждая, которой нет в VCF, читается как непрочитанная",
    "recompute.why.sites_older_than_catalogue": "файл позиций сделан для более раннего каталога, чем нынешний ({positions}); добавленные с тех пор позиции читаются как непрочитанные",
    "recompute.why.no_bam": "выравнивания (BAM) на этой машине нет, и ни одна настройка его не называет: `scholion choose-genome --bam /путь/к/sample.bam` записывает путь рядом с профилем — на этот запуск и на все следующие; `SCHOLION_GENOME_BAM=/путь/к/sample.bam` называет его только на один запуск",
    "recompute.why.no_index": "у выравнивания нет индекса; его делает `samtools index`",
    "recompute.why.no_reference": "референсная FASTA с файлом .fai не найдена, и ни одна настройка её не называет: `scholion choose-genome --reference /путь/к/reference.fa` записывает путь рядом с профилем; `SCHOLION_GENOME_REFERENCE=/путь/к/reference.fa` называет её только на один запуск",
    "recompute.why.no_bcftools": "bcftools не установлен",
    "recompute.why.no_clinvar": "опубликованного VCF ClinVar нет в папке генома; `scholion acmg-scan` называет единственный файл, который нужно скачать",
    "recompute.why.acmg_missing": "скрининг вторичных находок ACMG на этом геноме ни разу не запускался, а «не запускался» не значит «ничего не найдено»",
    "recompute.why.alignment_unreadable": "выравнивание не читается как BAM",
    "recompute.why.alignment_build_unknown": "сборку выравнивания не удалось определить по заголовку",
    "recompute.why.no_positions_in_build": "в каталоге нет позиций в сборке выравнивания",
    "recompute.hint_run": "`scholion recompute --yes` выполнит готовые шаги ({steps}) по порядку и покажет ход каждого; файл, который шаг перепишет, сначала копируется в архив.",
    "recompute.hint_nothing_ready": "Ничего здесь не может выполниться само; в каждой строке сказано, чего не хватает.",
    "recompute.running_now": "Пересчёт идёт сейчас; `scholion recompute --status` показывает, насколько он продвинулся.",
    "recompute.per_call_host": "Ничего не запущено: этот хост ({host}) запускает Scholion новым процессом на каждый вызов, и пересчёт, начатый здесь, остановился бы вместе с этим ответом. Ниже — план того, что нужно сделать; он выполняется из командной строки или со страницы (`scholion recompute --yes` или кнопка «Пересчитать»).",
    "recompute.busy": "Пересчёт уже идёт; `scholion recompute --status` показывает его, `--stop` останавливает.",
    "recompute.not_confirmed": "Ничего не запущено: пересчёт выполняется только после подтверждения.",
    "recompute.nothing_ready": "Ничего не запущено: нет шага, готового к выполнению.",
    "recompute.progress.step": "[{i}/{n}] {command}",
    "recompute.progress.items": "{done} из {total}",
    "recompute.progress.percent": "{pct}%",
    "recompute.progress.elapsed": "прошло {time}",
    "recompute.progress.left": "осталось около {time}",
    "recompute.job_step.waiting": "ждёт",
    "recompute.job_step.running": "идёт",
    "recompute.job_step.done": "готово",
    "recompute.job_step.failed": "ошибка",
    "recompute.job_step.stopped": "остановлено",
    "recompute.status.none": "Для этого профиля пересчёт не запускался.",
    "recompute.status.running": "Пересчёт идёт с {started}.",
    "recompute.status.finished": "Пересчёт закончен в {finished}.",
    "recompute.status.failed": "Пересчёт остановился в {finished} на шаге с ошибкой; следующие шаги не выполнялись.",
    "recompute.status.stopped": "Пересчёт остановлен в {finished}, как просили. Остановленный шаг ничего не отмечает как сделанное; повторный запуск начнёт его сначала.",
    "recompute.status.interrupted": "Пересчёт, начатый в {started}, прерван: его процесса больше нет. Оборванный шаг ничего не отмечает как сделанное, поэтому повторный запуск начнёт этот шаг сначала; копии файлов до запуска лежат в архиве.",
    "recompute.backup": "Копии переписанных файлов: {path}",
    "recompute.recorded": "Теперь данные записаны как используемые с {version}.",
    "recompute.not_recorded_since_unknown": "Версия не записана: данные не сообщали, с какой версией использовались, поэтому то, что просят прежние выпуски, не планировалось. `scholion recompute --since <версия>` это спланирует, а `scholion version --seen` запишет версию, когда вы проверите.",
    "recompute.remaining": "Не отмечено как сделанное: ещё открыты {by_hand} вручную и {needs_input}, которые не смогли выполниться.",
    "recompute.stop_requested": "Остановка запрошена: работа остановится после элемента, который читает сейчас.",
    "recompute.stop_not_running": "Пересчёт не идёт.",
    "coverage.progress": "ген {i} из {n}: {gene}",
    "coverage.progress_write": "записываю таблицу",
    "coverage.done": "✓ {genes} измерено по выравниванию ({seconds} с) → {path}",
    "coverage.without_clinvar": "генов без записи в ClinVar, а значит без координат и без строки: {n}. Карточка о каждом говорит, что таблица его не держит, — это правда и это не то же самое, что «прочитан плохо»",
    "coverage.stopped": "Остановлено после {measured} из {genes}; измеренное сохранено, следующий запуск продолжит с этого места.",
    "coverage.failed": "✗ измерение ничего не дало: {error}",
    "recompute.why.coverage_current": "таблица покрытия уже покрывает все гены, которые читают панели",
    "recompute.why.coverage_missing": "покрытие ваших генов никогда не измерялось, поэтому ни один ген панелей нельзя считать прочитанным",
    "recompute.why.coverage_older_than_panels": "таблица покрытия считалась по меньшему списку генов, чем читают панели сейчас",
    "recompute.why.no_samtools": "samtools не установлен",
    "sites.progress": "хромосома {i} из {n}: {chrom}",
    "sites.progress_merge": "объединение хромосом в один файл",
    "sites.done": "✓ {positions} сняты с выравнивания ({assembly}, {chromosomes}, {seconds} с) → {path}",
    "sites.failed": "✗ bcftools завершился с ошибкой на {step} (код {rc}): {error}",
    "sites.stopped": "Остановлено до замены файла; прежний файл остался как был.",
    "system.genetics.assumed_ref_hint": "{positions} не прочитаны, потому что позиции каталога не сняты с выравнивания; этот шаг планирует `scholion recompute`.",
    "web.recompute.open": "Что пересчитать",
    "web.recompute.h": "Пересчёт",
    "web.recompute.cli": "То же в терминале: scholion recompute --status",
    "web.recompute.start": "Запустить",
    "web.recompute.stop": "Остановить",
    "web.recompute.close": "Закрыть",
    "web.recompute.later": "Позже",
    "web.recompute.pending": "После этого обновления готовы к запуску {steps} пересчёта.",
    "web.recompute.confirm": "Выполнить готовые шаги ({steps}) сейчас? Файл, который шаг перепишет, сначала копируется в архив. Повторное чтение бланков или выравнивания может занять минуты; ход работы останется на этой странице и переживёт перезагрузку.",
    "count.results.one": "{n} результат",
    "count.results.few": "{n} результата",
    "count.results.many": "{n} результатов",
    "count.genes.one": "{n} ген",
    "count.genes.few": "{n} гена",
    "count.genes.many": "{n} генов",
    "count.bytes.one": "{n} байт",
    "count.bytes.few": "{n} байта",
    "count.bytes.many": "{n} байт",
    "count.abnormal.few": "{n} отклонения",
    "count.abnormal.many": "{n} отклонений",
    # родительный падеж: «из 21 показателя», «из 27 показателей»
    "count.markers_of.one": "{n} показателя",
    "count.markers_of.few": "{n} показателей",
    "count.markers_of.many": "{n} показателей",

    # ── назначения ───────────────────────────────────────────────────────
    "medications.empty": "Схема лечения пуста — назначений в профиле нет.",
    "medications.header": "**Схема лечения ({n}):**",

    # ── показатели (каталог профиля) ─────────────────────────────────────
    "markers.empty": "В профиле пока нет показателей.",
    "markers.header": "**Показателей в профиле: {n}**",
    "markers.note": "Пустой коридор — не ошибка: он берётся из вашего бланка, "
                    "и без него показатель выводится БЕЗ флага отклонения.",

    # ── радар здоровья ───────────────────────────────────────────────────
    "radar.overall": "**Общий индекс здоровья: {score}/100**",
    "radar.delta": "{delta} к прошлому измерению",
    "radar.domain_counts": "отклонений {abnormal} из {total}",
    "radar.domain_partial": "отклонений {abnormal} из {measured} измеренных — "
                            "в домене заявлено {total}",

    # ── второй взгляд перед визитом к врачу ──────────────────────────────
    "second_opinion.title": "**Второй взгляд перед визитом к врачу**",
    "second_opinion.abnormal": "**Отклонения ({n}):**",
    "second_opinion.no_abnormal": "**Отклонений нет.**",
    "second_opinion.stale": "давнее, не текущий статус",
    "second_opinion.pgx": "**Фармакогенетика — на будущее ({n}):**",
    "second_opinion.pgx_none": "**Фармакогенетика:** значимых пометок нет.",
    "second_opinion.tests": "**Предложения анализов и неразрешённые кандидаты ({n}):**",
    "second_opinion.tests_none": "**Ожидающих кандидатов справочника нет. Это не доказывает, что анализы не нужны.**",
    "second_opinion.note": "Это список вопросов к врачу, а не назначение.",

    # ── личные показатели здоровья ───────────────────────────────────────
    "metrics.title": "**Личные показатели здоровья**",
    "metrics.age": "возраст {value}",
    "metrics.height": "рост {value} см",
    "metrics.bmi": "ИМТ {value} ({category})",
    "metrics.empty": "Пока не заполнено.",
    "metrics.empty_hint": "Внесите вес/сон/шаги во вкладке «Показатели».",

    # ── предложения по анализам ──────────────────────────────────────────
    "tests.none": "На доступных данных профиля ни одно правило справочника не сработало. Это не доказывает, что анализы не нужны.",
    "tests.header": "**Предложения анализов и неразрешённые кандидаты справочника** ({n}):",
    "tests.proposal_withheld": "\u041f\u0440\u0435\u0434\u043b\u043e\u0436\u0435\u043d\u0438\u0435 \u0430\u043d\u0430\u043b\u0438\u0437\u0430 \u043d\u0435 \u043f\u043e\u0434\u0434\u0435\u0440\u0436\u0430\u043d\u043e: \u043d\u0435\u0434\u043e\u0441\u0442\u0430\u0442\u043e\u0447\u043d\u043e \u0434\u043e\u043a\u0430\u0437\u0430\u0442\u0435\u043b\u044c\u0441\u0442\u0432 \u0434\u043b\u044f \u0430\u0432\u0442\u043e\u043c\u0430\u0442\u0438\u0447\u0435\u0441\u043a\u043e\u0439 \u0440\u0435\u043a\u043e\u043c\u0435\u043d\u0434\u0430\u0446\u0438\u0438.",
    "tests.not_an_order": "\u0421\u0440\u0430\u0431\u0430\u0442\u044b\u0432\u0430\u043d\u0438\u0435 \u043f\u0440\u0430\u0432\u0438\u043b\u0430 \u0441\u043f\u0440\u0430\u0432\u043e\u0447\u043d\u0438\u043a\u0430 \u0441\u0430\u043c\u043e \u043f\u043e \u0441\u0435\u0431\u0435 \u043d\u0435 \u0443\u0441\u0442\u0430\u043d\u0430\u0432\u043b\u0438\u0432\u0430\u0435\u0442 \u043d\u0435\u043e\u0431\u0445\u043e\u0434\u0438\u043c\u043e\u0441\u0442\u044c \u0430\u043d\u0430\u043b\u0438\u0437\u0430.",
    "tests.basis": "{claim}: {detail}",
    "tests.claim.suggest": "Основание выбора анализа",
    "tests.claim.why": "Основание причины",
    "tests.claim.condition": "Основание применимости условия",
    "tests.claim.priority": "Основание приоритета",
    "tests.claim.specialist": "Основание направления",
    "tests.claim.recheck": "Основание срока контроля",
    "conclusion.missing.claim_text": "текст утверждения",
    "conclusion.missing.timing": "корректный явно заданный интервал",
    "conclusion.missing.individual_applicability": "подтверждённая индивидуальная применимость",
    "conclusion.missing.unit_match": "совпадение единиц цели и наблюдения",
    "conclusion.missing.target_value": "конечное значение цели и корректное сравнение",
    "tests.specialist": "к кому: {name}",
    "tests.why": "зачем: {text}",
    "tests.nothing_pending": "Ожидающих кандидатов справочника нет; записанный контроль приведён ниже. Это не полная оценка потребности в анализах.",
    "tests.rule_error": "Предложение анализа не оценено: {name}.",
    "tests.proposal_unavailable": "выбор анализа",
    "tests.routine_header": "**Плановый контроль — уже сдано, следим по интервалу:**",
    "tests.done": "{name} — измерено {date}, повтор ~через {months} мес.",

    # ── цель ─────────────────────────────────────────────────────────────
    "goal.not_set": "Цель ещё не задана. В profile/health_goals.json под "
                    "`_meta._example` лежит заполненный пример — перенесите его на "
                    "верхний уровень и перепишите под свою цель.",
    "goal.title_default": "Цель",
    "goal.origin.complaint": "жалоба",
    "goal.origin.lab": "анализ",
    "goal.origin.genome": "геном",
    "goal.origin.history": "анамнез",
    "goal.origin.clinician": "врач",
    "goal.origin.prevention": "профилактика",
    "goal.origin.unspecified": "происхождение не записано — нужно уточнить",
    "goal.origin.line": "Происхождение: {origin} · {reason}",
    "goal.origin.invalid": "Выберите происхождение цели и укажите причину; из измерений происхождение не выводится.",
    "goal.origin.stale": "Цель изменилась или больше не существует. Обновите страницу перед записью происхождения.",
    "goal.origin.heading": "Записанные цели и их происхождение",
    "goal.origin.edit": "Записать происхождение",
    "goal.origin.choose": "Выберите указанное происхождение",
    "goal.origin.reason": "Причина со слов человека или врача",
    "goal.origin.saved": "Происхождение записано; цель и измерения не изменены.",
    "genome.route.decision_now": "решение сейчас",
    "genome.route.first_lab": "сначала анализ",
    "genome.route.no_marker": "без маркёра",
    "genome.route.notice": "Только маршрут данных — не назначение анализа и не решение о лечении.",
    "genome.route.line": "Маршрут: {label} · {reason}",
    "genome.route.known_marker": "указанное измерение доступно; клиническая интерпретация по-прежнему требует собственного основания позиции",
    "genome.route.undeclared_marker": "в этой сборке не указана независимо обоснованная связь с лабораторным маркёром; это не доказывает, что маркёра не существует",
    "genome.route.block.reference_only": "справочник, а не чтение данных этого человека",
    "genome.route.block.evidence_level": "уровень доказательности не поддерживает вывод",
    "genome.route.block.basis": "у клинической формулировки нет полного собственного основания",
    "genome.route.block.genotype": "генотип не прочитан положительно",
    "genome.route.block.confirmation": "чтение ещё требует подтверждения",
    "genome.route.block.measurement": "в текущих данных нет точного датированного измерения с единицами",
    "genome.route.block.marker_basis": "связь с маркёром удержана: независимое основание неполно",
    'clinical.summary': 'Для автоматического клинического вывода не указаны {missing}. Результат чтения сохранён.',
    'system.row.allele_present': 'указанный аллель присутствует; само по себе это не клиническая находка',
    "system.row.withheld": "автоматическая клиническая находка не установлена: основание неполно",
    'system.q.withheld': '{gene} {rsid}: {reason} Есть ли достаточное самостоятельное основание для клинической интерпретации?',
    "panel.withheld_count": "Записей A/B с неполным основанием автоматической клинической находки: {n}. Доступные интерпретации показаны с доверием и ограничениями.",
    "clinical.basis": "Основание: {detail}",
    "clinical.withheld": "Основание автоматического клинического вывода неполно",
    "clinical.dose_unresolved": "Формулировкам дозового контекста недостаёт полного независимого основания; записанная доза не меняется.",
    "clinical.genome_limit": "Генотипы и число копий аллелей справочника — не индивидуальные оценки риска и не рекомендации по лечению.",
    "clinical.penetrance_limit": "Эта сборка передаёт классификации источника; индивидуальную пенетрантность она не оценивает и диагнозов не ставит.",
    "clinical.lipid_counts": "Прочитано позиций PCSK9: {read}; носителей аллелей справочника: {carriers}. Эти числа — не оценка риска.",
    "clinical.display_limit": "Индексы отображения сравнивают записанные значения с ориентирами справочника, а не клиническими целями. Цвет и движение не оценивают здоровье, риск или пользу лечения.",
    "clinical.model_limit": "Расчёт популяционной модели, не индивидуальный прогноз и не рекомендация лечения. Девять записанных лабораторных значений и календарный возраст входят в опубликованную формулу; метилирование ДНК здесь не измеряется.",
    "clinical.recorded_focus": "Записанные фокус и заметки о рычагах из focus.json этого контейнера, не клинический совет Scholion. Записанные ожидания — не измеренные эффекты лечения.",
    "goal.as_of": "данные на {date}",
    "web.metrics.from_device": "{device}, {date}",
    "web.metrics.from_hand": "введено вручную, {date}",
    "web.metrics.also_hand": "вручную: {value} ({date})",
    "web.metrics.also_device": "{device}: {value} ({date})",
    "goal.no_now.unknown_metric": "в профиле нет такого ряда",
    "goal.no_now.several_devices": "это измеряет больше одного прибора — в цели "
                                   "надо назвать, чей ряд: wear:garmin:<метрика>",
    "goal.no_now.empty_series": "ряд есть, точек в нём пока нет",
    "goal.measured_by": "измерено прибором {device}",
    "goal.headline": "Одной фразой: {text}",
    "goal.targets_header": "Целевые показатели (сейчас → цель · лучшее):",
    "goal.best": "лучшее {value}",
    "goal.live_note": "Значения и ряды — ЖИВЫЕ из единой модели данных "
                      "(labs.json + wearable_trends.json).",
    "goal.progress_rule": "Прогресс = жир вниз при мышце на месте.",

    # ── находки ClinVar ──────────────────────────────────────────────────
    "clinvar.how_to_run": "Аннотация ClinVar — часть подготовки генома, она запускается из "
                          "исходного дерева проекта, а не из установленного пакета. Весь "
                          "путь описан в `scholion doc preparing-the-genome`.",
    "capabilities.title": "**Что умеет эта сборка** — Scholion {version}, команд: {n}",
    "capabilities.how_to_read": "Собрано из разборщика команд и карты входов, поэтому отстать от "
                                "них не может. Если выданная вам инструкция и этот список "
                                "расходятся — прав список: это сборка, которая перед вами. "
                                "Каждая команда принимает `--json`.",
    "capabilities.reads_h": "Только читают — команд: {n}. Безопасно вызывать, чтобы ответить на вопрос.",
    "capabilities.writes_h": "МЕНЯЮТ данные — команд: {n}. Не для ответа на вопрос. Двух родов, помечено на каждой строке: одни СОЧИНЯЮТ значения в профиль — такие модели как инструмент не выдаются никогда; другие ПЕРЕНОСЯТ в профиль собственные документы человека и ничего не выдумывают — такие модели доверить можно.",
    "capabilities.kind.authors": "сочиняет значения — модели не выдаётся",
    "capabilities.kind.transcribes": "переносит собственные документы человека",
    "capabilities.face.web": "есть в веб-интерфейсе",
    "capabilities.face.through": "своего инструмента нет — достигается через {tools}",
    "clinvar.low_confidence": "низкая достоверность (0-1 звезды): уровень пересмотра не подтверждает это с силой, которую подразумевает класс",
    "clinvar.low_confidence_note": "{n} из них опираются на пересмотр ClinVar 0-1 звезды — патогенная трактовка на таком уровне — самый переоценённый класс для потребительского секвенирования; воспринимать как повод перепроверить, а не как находку.",
    "clinvar.empty": "Значимых вариантов ClinVar в вашем VCF не извлечено.",
    "clinvar.header": "**Клинически значимые находки (ClinVar): {n}**",
    "clinvar.shown": "(показаны первые {n})",
    "clinvar.how_to_read": "**Как это читать.**",

    # ── вторичные находки ACMG ───────────────────────────────────────────
    "acmg.unread_header": "Прочитано недостаточно глубоко для решения — генов панели: {n}. Отрицательный результат по ним не является утверждением:",
    "acmg.needs_phase_header": "Находок в генах, которым нужны обе повреждённые копии, обнаруженных как две гетерозиготы: {n}. Лежат ли они на разных хромосомах — а именно это делало бы их биаллельными — нефазированный файл сказать не может; в цис человек обычный носитель. Разрешается генотипом родителя или длинными ридами:",
    "acmg.needs_class_header": "Находок в генах, которые ACMG репортит только для узкого класса вариантов: {n} — класс нужно установить, прежде чем это станет находкой:",
    "acmg.how_to_run": "Запустите `scholion acmg-scan` — он сверит ваш VCF со списком генов "
                       "ACMG Secondary Findings. Ему нужен опубликованный файл ClinVar для вашей "
                       "сборки и больше ничего, а когда файла нет — он печатает ту самую "
                       "единственную загрузку. Ассистент запускает тот же скан через "
                       "sch_recompute, с согласия человека.",
    "acmg.header": "**Вторичные находки — {version}** ({genes} генов, проверено {scanned})",
    "acmg.reportable": "**Требует обсуждения с генетиком: {n}**",
    "acmg.coverage_unknown": 'Покрытие генов ещё не измерено. Пока неизвестно, какую часть выбранных генов удалось проверить.',
    "acmg.negative_qualified": 'Часть генов проверена не полностью: из {genes} генов у {weak} покрытие ниже {threshold} % при глубине 10×, для {unmeasured} покрытие неизвестно. В этих участках могут остаться необнаруженные варианты.',
    "acmg.no_reportable": "Находок, подлежащих действию, нет.",
    "acmg.no_alt_records": "Записей ClinVar по генам панели без альтернативного аллеля: {count}. Для этих записей скрининг не даёт личного результата.",
    "acmg.carriers": "Носительство (для себя не значимо, значимо для планирования "
                     "семьи): {n}",
    "acmg.caveat": "Пустой результат не значит «генетических рисков нет»: короткие чтения "
                   "не видят структурные варианты, экспансии повторов и регионы с псевдогенами.",

    # ── полигенные риски ─────────────────────────────────────────────────
    "prs.not_ready": "Полигенные баллы ещё не рассчитаны.",
    "prs.title": "**Полигенные риски (PGS)**",
    "prs.reliable": "{reliable}/{total} надёжных",
    "prs.population_not_stated": "⚠ перцентили посчитаны относительно референсной популяции {population}, и это ДЕФОЛТ — вас не спрашивали. Перцентиль это положение внутри популяции; относительно чужой это не ваше положение. `scholion profile --ancestry EUR|AFR|EAS|SAS|AMR`",
    "prs.reference": "референс {population}",
    "prs.above_average": "Заметно выше среднего (скрининг):",
    "prs.withheld_by_sex": "не показан: признак существует только у пола {sex}, а перцентиль про орган, которого у читателя нет, не становится меньшей ошибкой оттого, что напечатан вежливо",
    "prs.withheld_sex_unknown": "Не показан: признак применим только к полу {sex}, а пол в профиле не указан.",
    "prs.caveat.strand_ambiguous": "Пары A/T и C/G совпадают на обеих цепях. Без установленной ориентации модели нельзя подтвердить число копий аллеля эффекта у гомозиготы и проверенный перцентиль; нужна проверка источника для точного файла модели. Для чипа сохраняется предупреждение о неоднозначности.",
    "prs.caveat.missing_as_zero": "вариант модели, отсутствующий в вашем файле, просто не добавляется к сумме — арифметически это импутация нулевой дозы, и она смещает скор вниз; какая доля ВЕСА модели реально присутствовала, измеряется и показывается, а перцентиль ниже порога снимается с доверия, а не снабжается сноской",
    "prs.caveat.hard_genotypes": "только жёсткие генотипы: неуверенный вызов учитывается как уверенный, без дозировки",
    "prs.caveat.panel_out_of_date": "Эти перцентили посчитаны против панели {used}, а по вашему геному определена {applies}. Перцентиль — это место внутри популяции; против другой это не ваше место. Пересчитайте, чтобы одно сошлось с другим.",
    "prs.caveat.panel_defaulted": "Сохранённые результаты используют референсную панель {used}, но в этом профиле популяция пока не определена и основание выбора панели не подтверждено. При наличии подходящих данных подготовка генома определяет популяцию автоматически.",
    "prs.caveat.panel_missing": "Для сохранённых PGS не записана референсная популяция расчёта. Текущее определение популяции по геному не устанавливает, какую панель использовал старый расчёт; проверьте или пересоберите отчёт.",
    "prs.population.reason.no_vcf": 'нет однозначно подключённого генома',
    "prs.population.reason.no_bam": 'для подготовки полных генотипов нужен BAM',
    "prs.population.reason.no_index": 'нет индекса BAM',
    "prs.population.reason.no_reference": 'нет референса FASTA с индексом',
    "prs.population.reason.no_bcftools": 'недоступен bcftools',
    "prs.population.reason.build_mismatch": 'сборки генома, BAM и референса различаются или не определены',
    "prs.population.reason.genotyping_failed": 'подготовка генотипов завершилась ошибкой',
    "prs.population.reason.determined": 'определение больше не соответствует исходным файлам',
    "prs.population.reason.current": 'определение больше не соответствует исходным файлам',
    "prs.population.preparing": 'Определяется референсная популяция генома…',
    "prs.population.scope": 'Это грубое определение референсной панели, а не этнической принадлежности или долей происхождения. Для каждой генетической модели по-прежнему нужны собственные основания и калибровка.',
    "prs.population.reason.needs_genotypes": "нет подготовленных генотипов",
    "prs.population.reason.insufficient_genotypes": "слишком мало независимых позиций с подтверждённой глубиной",
    "prs.population.reason.invalid_genotypes": "генотипы или карта rsID не могут быть надёжно прочитаны",
    "prs.population.reason.reference_unavailable": "недоступны подходящие референсные частоты",
    "prs.population.reason.ambiguous": "сравнение референсных панелей неоднозначно",
    "prs.population.reason.sample_mismatch": "подготовленные генотипы и вход PGS относятся к разным образцам",
    "prs.population.unresolved": "Референсную популяцию не удалось определить автоматически ({reason}). Подготовьте прочитанные с известной глубиной позиции долголетия и карту rsID рядом с входом PGS, затем повторите расчёт. Европейская панель не подставлена молча.",
    "prs.population.genome": "Референсная популяция определена автоматически по геному: {population}.",
    "prs.population.stated": "Референсная популяция явно переопределена в профиле: {population}.",
    "prs.population.matches": "Сохранённые PGS рассчитаны относительно {population}; референсные панели совпадают.",
    "prs.population.source_unrecorded": "Источник первоначального выбора панели не записан в старых результатах; пригодность их калибровки проверяется отдельно.",
    "prs.caveat.reference_panel": "перцентиль — это положение внутри референсной выборки; пакет расчёта пинуется по версии, а не по хешу, а референсная панель, которую он скачивает при первом запуске, не пинуется вовсе — две машины в принципе могут поставить один и тот же геном относительно разных референсных данных",
    "prs.no_model": "нет модели",
    "prs.measure_legend": "Под каждым перцентилем — УСТОЙЧИВОСТЬ числа (его разброс по пяти референсным популяциям · разброс по моделям, посчитанным для признака · доля модели, покрытая вашим файлом) и ИНФОРМАТИВНОСТЬ модели (AUROC — как часто один балл отличает случай от не-случая · что диапазон балла от P10 до P90 делает с исходом, в расчёте на стандартное отклонение, как это указывает каталог). «не записано» значит, что величины нет на этой машине, а не что она мала.",
    "prs.measure_line": "устойчивость: {stability} | информативность: {informativeness}",
    "prs.stab_ancestry": "по {pops} перцентиль расходится на {pp} п.п.",
    "prs.stab_ancestry_missing": "разброс по популяциям не записан",
    "prs.stab_models": "по {models} — на {pp} п.п.",
    "prs.stab_models_missing": "разброс по моделям не записан — пересчитайте панель, чтобы он появился",
    "prs.stab_coverage": "покрытие {pct} %",
    "prs.info_auroc": "AUROC {auroc}",
    "prs.info_ratio": "{kind} P90 против P10 ×{x}",
    "prs.info_shift": "P90 против P10 сдвигает признак на {value} в единицах самого исследования",
    "prs.info_missing": "размер эффекта моделью не указан",
    "prs.models_line": "    · посчитано {scored} из {candidates}; не посчитано {not_scored} — за пределом --models {limit}",
    "count.models.one": "{n} модель",
    "count.models.few": "{n} модели",
    "count.models.many": "{n} моделей",
    "count.candidates.one": "{n} кандидат",
    "count.candidates.few": "{n} кандидата",
    "count.candidates.many": "{n} кандидатов",
    "count.populations.one": "{n} референсная популяция",
    "count.populations.few": "{n} референсные популяции",
    "count.populations.many": "{n} референсных популяций",
    "prs.evidence_legend": "Уровень доказательности: ✚ клинически валидировано · "
                           "· вспомогательный контекст · без метки — исследовательский уровень",

    # ── слой долголетия ──────────────────────────────────────────────────
    "longevity.verdict.see_apoe": "читается в карточке APOE выше",
    "longevity.verdict.plus": "носитель, полная доза",
    "longevity.verdict.plus_partial": "носитель, одна копия",
    "longevity.verdict.lean_plus": "скорее в плюс",
    "longevity.verdict.good": "благоприятный вариант",
    "longevity.verdict.neutral": "без эффекта в эту сторону",
    "longevity.verdict.flag": "вариант, о котором стоит знать",
    "longevity.not_ready": "Слой долголетия ещё не построен.",
    "longevity.title": "**Долголетие — генетический слой (LongevityMap)**",
    "longevity.apoe": "APOE: **{epsilon}** (rs429358={rs429358}, rs7412={rs7412})",
    "longevity.key_markers": "Ключевые маркёры:",
    "longevity.carries": "несёт аллель",
    "longevity.significant": "Значимых носительств: {carriers} в {genes}.",
    "longevity.genes_first": "Гены (первые): {genes}",
    # предложный падеж: «в 1 гене», «в 30 генах»
    "count.genes_in.one": "{n} гене",
    "count.genes_in.few": "{n} генах",
    "count.genes_in.many": "{n} генах",

    # ── образ жизни (носимые устройства) ─────────────────────────────────
    "lifestyle.empty": "Данных образа жизни (носимые устройства) пока нет.",
    "lifestyle.title": "**Образ жизни (носимые устройства)**",
    "lifestyle.fitness_score": "индекс отображения: {score}/100",
    "lifestyle.coverage": "дней с измерением: {n} (из {days})",
    "lifestyle.not_distinguishable": "движение за эти месяцы — {delta} {unit}, а различить эти данные способны разницу от {mdd} — поэтому направление не утверждается",
    "lifestyle.improving": "к ориентиру справочника",
    "lifestyle.worsening": "от ориентира справочника",
    "lifestyle.comparable_from": "ряд сопоставим с {date} (раньше — другой прибор)",
    "lifestyle.workouts": "Тренировки за всё время (топ): {items}",

    # ── сверка бланков с профилем ────────────────────────────────────────
    "reconcile.title": "**Сверка бланков ↔ профиль (labs.json)**",
    "reconcile.folder": "Папка: {path}",
    "reconcile.pdf_total": "PDF всего: {n}",
    "reconcile.pdf_non_lab": "не-лабораторных/прочих: {n}",
    "reconcile.points_matched": "совпало точек: {n}",
    "reconcile.markers_seen": "распознано маркеров: {n}",
    "reconcile.unreadable": "НЕ ПРОЧИТАНО ({n}) — возможны потерянные данные, откройте файлы "
                            "на Mac (материализация iCloud) и повторите:",
    "reconcile.bytes": "{bytes}",
    "reconcile.all_readable": "Нечитаемых файлов нет — все PDF отдали текст.",
    "reconcile.missing": "ПРОПУЩЕНО в профиле ({n}) — есть в бланке, нет в labs.json:",
    "reconcile.no_missing": "Пропущенных точек нет — все распознанные значения из бланков "
                            "есть в профиле.",
    "reconcile.mismatch": "РАСХОЖДЕНИЯ ({n}) — дата совпадает, значение отличается "
                          "(ошибка распознавания или конфликт единиц → ручная проверка):",
    "reconcile.mismatch_row": "{marker} {date}: в бланке {pdf} ≠ в профиле {profile}",
    "reconcile.provenance": "Провенанс записан: {path}.",
    "reconcile.read_only": "Инструмент только читает — labs.json не меняется.",
    "reconcile.how_to_fill": "Пропуски заносить командой ingest-labs или вручную "
                             "после проверки.",

    # ── справка об образе жизни ──────────────────────────────────────────
    "brief.not_compiled": "Справка не составлена: {reason}",
    "brief.title_default": "Справка об образе жизни",
    "brief.compiled": "составлена {date}",
    "brief.needs_review": "ТРЕБУЮТ ПЕРЕСМОТРА (появились новые данные после последней правки):",
    "brief.stale_block": "{title} — правился {reviewed}, свежие данные {newest}",
    "brief.review_hint": "что пересмотреть: {text}",
    "brief.actions": "ЧТО СДЕЛАТЬ",
    "brief.dropped": "СНЯТЫЕ ТРЕВОГИ",

    # ── фокус внимания ───────────────────────────────────────────────────
    "focus.not_set": "Фокус не задан.",
    "focus.title": "**Фокус внимания: {title}**",
    "focus.since": "с {date}",
    "focus.now": "**{label}:** сейчас {value}",
    "focus.as_of": "на {date}",
    "focus.last_nights_export": "последние {nights} экспорта "
                                "({window_from} → {window_to}): {value} {unit}",
    "focus.last_nights": "последние {nights}: {value} {unit}",
    "focus.baseline": "база {value} ({note})",
    "focus.shift": "сдвиг {delta} ({direction})",
    "focus.target": "ориентир {value} {unit} — {note}",
    "focus.levers": "**Рычаги** (наблюдения по собственным данным, не предписания):",
    "focus.lever": "{title} — ожидаемый эффект {expected}",
    "focus.lever_now": "сейчас: {text}",
    "focus.journal": "**Журнал эпизодов:**",
    "focus.tracks": "**ЦЕЛИ ({n}):**",
    "focus.closed": "закрыто: {text}",
    "focus.evidence": "**Что уже сделано инструментально ({n}):**",
    "focus.does_not_answer": "не отвечает: {text}",
    "focus.open": "**Осталось открытым:**",
    "focus.questions": "**Вопросы:**",
    "count.nights.one": "{n} ночь",
    "count.nights.few": "{n} ночи",
    "count.nights.many": "{n} ночей",

    # ── статус генома ────────────────────────────────────────────────────
    "genome_status.connected": "**Геном подключён.**",
    "genome_status.several_files": "**В папке лежит {count} геномных файлов, и ни один из них не «тот самый», пока вы не скажете, какой.** Читать тот, что первый по алфавиту, — это как раз способ ответить про APOE по первой хромосоме в наборе по хромосомам и ответить про того, чьё имя раньше в алфавите, в папке на двоих. И то и другое выглядит как ответ.",
    "genome_status.several_files_fix": "Выберите свой файл генома командой {cmd} или укажите полный путь к нему в переменной SCHOLION_GENOME_VCF.",
    "genome_status.several_files_patient_fix": "Выберите файл для этого пациента командой {cmd}.",
    "genome_status.several_samples": "**В файле {count} образцов — {names} — а десятая колонка не является именем человека.** Трио или совместный вызов кладут нескольких людей рядом; чтение первого молча выдаёт другого, возможно родственника, за вас.",
    "genome_status.several_samples_fix": "Скажите, какой образец ваш: {cmd}",
    "genome_status.sample": "Образец: {name}",
    "genome_status.sample_not_found": "**Названного образца в этом файле нет.** В нём есть: {names}.",
    "genome_status.sample_not_found_fix": "Назовите один из них: {cmd}",
    "genome.refused_head.sample_not_found": "образца, названного в SCHOLION_GENOME_SAMPLE, в этом файле нет.",
    "genome.refused_head.sample_not_chosen": "в файле несколько образцов, и ни один не выбран.",
    "genome.refused.sample_not_found": "Координата найдена, и файл тоже. Образца, названного в `SCHOLION_GENOME_SAMPLE`, среди образцов файла нет — `scholion genome-status` перечисляет те имена, которые в файле есть.",
    "genome.refused.sample_not_chosen": "Координата найдена. В файле несколько образцов, и ни один не выбран; `SCHOLION_GENOME_SAMPLE` говорит, какой ваш.",
    "genome_status.foreign_head": "**Читаемого VCF нет — но папка не пуста, и то, что в ней лежит, это геномные данные.**",
    "genome_status.foreign_bcf": "  · {path} — BCF. Конвертируется один раз: `bcftools view -Oz -o <файл>.vcf.gz {path} && tabix -p vcf <файл>.vcf.gz`",
    "genome_status.foreign_vcf_container": "  · {path} — VCF в контейнере, в который читатели не умеют позиционироваться. Пережмите bgzip и постройте индекс.",
    "genome_status.foreign_gvcf": "  · {path} — gVCF: в нём референсные блоки, а не строка на позицию, и позиция внутри блока — не строка. Сначала преобразуйте в обычный VCF (`bcftools convert --gvcf2vcf`).",
    "genome_status.foreign_alignment": "  · {path} — выравнивание (BAM/CRAM), а не вызванные варианты. Это вход конвейера, а не его выход: `scholion doc preparing-the-genome`, §5.",
    "genome_status.foreign_reads": "  · {path} — сырые риды (FASTQ). Их нужно сначала выровнять и вызвать варианты; путь описан в `scholion doc preparing-the-genome`.",
    "genome_status.foreign_archive": "  · {path} — архив. Распакуйте и оставьте в папке сам файл; вслепую архивы здесь не открываются.",
    "genome_status.foreign_array": "  · {path} — выгрузка потребительского чипа, которую не удалось прочитать как чип. `scholion genome-status` называет вендора, когда узнаёт файл.",
    "genome.sample_not_chosen": "в файле несколько образцов ({names}), и ни один не выбран — SCHOLION_GENOME_SAMPLE говорит, какой ваш",
    "genome.no_coordinate": "координаты нет",
    "genome.contig_not_in_file": "В файле нет контига {chrom} вовсе, поэтому пустой ответ здесь ничего не говорит о человеке — это не референс.",
    "genome.refused_head.contig_not_in_file": "в файле нет такой хромосомы.",
    "genome.no_row_and_build_unknown": "Строки на этой позиции нет, и сборка, на которой вызван файл, не установлена. Эти два дают одну и ту же тишину: позиция, прочитанная не в той системе координат, пуста ровно по той же причине, что и позиция без варианта. Названная сборка решает это одной переменной — `SCHOLION_GENOME_ASSEMBLY=GRCh37 scholion genome <rsid>`.",
    "genome.refused_head.no_row_and_build_unknown": "на этой позиции ничего, и сборка файла не установлена.",
    "genome.refused_head.sample_not_chosen_result": "в файле несколько образцов, и ни один не выбран.",
    "genome.refused_head.no_file": "полная геномная база ещё не подключена.",
    "genome.refused_head.unreadable_file": "геномный файл на месте и не читается.",
    "genome.refused_head.assembly_unsupported": "файл в сборке, в которой этот каталог отвечать не умеет.",
    "genome.refused_head.chosen_missing": "выбранного файла генома больше нет на месте, и другой не подставлен: подставить другой значило бы ответить не из того файла, который выбрали",
    "genome.refused_head.several_files": "геномных файлов больше одного, и ни один не выбран.",
    "genome.refused_head.several_samples": "в файле несколько образцов, и ни один не выбран.",
    "genome.refused_head.foreign_input": "в папке есть геномные данные, но нет читаемого VCF.",
    "genome.refused_head.subject_unreadable": "файл, который говорит, чей это геном, не читается, поэтому геном не читается.",
    "genome.refused_head.composition_unread": "не удалось прочитать, что несёт этот файл, поэтому отсутствующая строка — не референс.",
    "genome.refused_head.another_person": "геном в папке принадлежит другому человеку, чем этот профиль, и поэтому не читается.",
    "genome.refused_head.engine_unknown": "в SCHOLION_GENOME_ENGINE названо не то, чем этот проект умеет читать.",
    "genome.refused_head.engine_missing": "читатель, названный в SCHOLION_GENOME_ENGINE, здесь не установлен.",
    "genome.refused_head.no_engine": "геномный файл на месте, а читателя не установлено.",
    "genome.refused_head.multiallelic": "у позиции больше одного альтернативного аллеля.",
    "genome.refused.multiallelic": "Координата известна, и наблюдённые здесь аллели тоже "
                                   "({alleles}). Какой из альтернативных имела в виду работа — "
                                   "в источнике не сказано, и сборка не выбирает за него: "
                                   "генотип, сравнённый с угаданным аллелем, хуже, чем "
                                   "несравнённый. Альтернативных аллелей на позиции: {n}.",
    "genome.refused.no_file": "Координата найдена, но полная геномная база ещё не подключена (нужны genome/*.vcf.gz + .tbi).",
    "genome.refused.no_answer": "Координата найдена, файл подключён, но читатель не вернул на этой позиции ничего — чаще всего это отсутствующий или сломанный индекс (`.tbi`/`.csi`). `scholion genome-status` говорит, какой. Пустой ответ — это не референс, и как референс он не подаётся.",
    "genome.refused.unreadable_file": "Координата найдена. Файл в геномной папке в таком виде не читается — `scholion genome-status` печатает одну команду, которая это чинит. Ничего не отсутствует и ничего не нужно добывать.",
    "genome.refused.assembly_unsupported": "В индексированном геноме используется сборка, для которой в каталоге нет координат. Результат чтения локуса недоступен. `scholion genome-status` показывает сборку и шаги подготовки.",
    "genome.refused.several_files": "Координата найдена. Геномных файлов в папке больше одного, и какой из них ваш — не нам угадывать: `SCHOLION_GENOME_VCF` говорит это одной переменной.",
    "genome.refused.several_samples": "Координата найдена. В файле несколько образцов — трио или совместный вызов, — и чтение первой колонки выдало бы за вас другого человека. `SCHOLION_GENOME_SAMPLE` говорит, какой образец ваш.",
    "genome.refused.foreign_input": "Координата найдена. В папке лежат геномные данные, которые не являются читаемым VCF — `scholion genome-status` называет каждый файл и то, что ему нужно.",
    "genome.refused.subject_unreadable": "Координата найдена, файл тоже — но SUBJECT.json рядом с ним, файл, который говорит, чей это геном, не читается. Он пишется только рядом с геномом, который не принадлежит этому профилю, поэтому из генома ничего не читается, пока он снова не прочитается. Исправьте или восстановите его; рядом с вашим собственным геномом такого файла нет.",
    "genome.refused.another_person": 'Координата найдена, файл тоже — но SUBJECT.json в папке говорит, что геном — опубликованный референсный образец, а в этом профиле данные другого человека. Генотип одного рядом с лабораторной историей другого даёт выводы ни о ком, поэтому ничего не читается. Дайте референсному геному собственный профиль: `scholion init --dir <папка> --subject reference`, затем укажите SCHOLION_PROFILE_DIR и SCHOLION_GENOME_DIR.',
    "genome.refused.no_engine": "Координата найдена и файл на месте, но не установлено ни одного читателя: bcftools, pysam или рабочий индекс `.tbi` рядом с файлом.",
    "genome.refused_head.truncated": "геномный файл обрывается раньше своего конца: он оборван, и за обрывом прочитать нечего.",
    "genome.refused_head.pass_failed": "проход по геномному файлу остановился на середине, и из него не читается ничего.",
    "genome.refused_head.needs_index": "файл слишком велик, чтобы читать его за один проход, и ему нужен индекс.",
    "genome.refused_head.alleles_not_comparable": "генотип называет аллель, которую нельзя записать рядом с собственной аллелью этого локуса.",
    "genome.refused_head.not_sequenced": "вход — чип, а вопрос по области чипу не задать.",
    "genome.unreadable_truncated": "файл обрывается без завершающего блока, который bgzip всегда пишет последним: он оборван — копированием или загрузкой, не дошедшими до конца. Из него не читается ничего, потому что у позиции за обрывом нет строки и она ответила бы «референс». Возьмите полную копию и сравните размеры.",
    "genome.unreadable_pass_failed": "Чтение геномного файла прервано из-за ошибки ({detail}). Результаты генотипирования по этому чтению недоступны. Проверьте целостность файла командой `gzip -t`.",
    "genome.unreadable_composition_unread": "файл не удалось прочитать, чтобы понять, какие варианты в нём есть ({detail}). Без этого отсутствующую строку не отличить от варианта, которого этот файл не несёт вовсе, поэтому она не выдаётся за референс. Проверьте, что файл цел и читается, и спросите снова.",
    "genome.unreadable_reader_failed": "чтение в этой позиции не удалось ({detail}). Здесь ничего не прочитано: неудачное чтение ничего не говорит о человеке, а ответ «референс» стал бы утверждением о нём, сделанным из ошибки. Проверьте, что индекс лежит рядом с файлом и соответствует ему (`tabix -p vcf` его пересоздаст), и спросите снова.",
    "genome.unreadable_not_a_vcf": "файл не открывается как VCF — его первая строка не заголовок VCF. Из него не читается ничего.",
    "genome.too_large_for_one_pass": "у файла нет индекса, и он больше {mb} МБ, которые читатель за один проход готов взять: дальше один проход — не ожидание, а зависание. Что это закрывает: индекс — `bgzip` + `tabix -p vcf` — или `SCHOLION_LINEAR_MAX_MB`, поднятый тем, кто готов ждать.",
    "genome.alleles_not_comparable": "строка на этой позиции — {ref}>{alt}, генотип — «{value}»: он называет рядом с собственной аллелью этого локуса аллель другой длины или делецию, накрывающую это основание. Записать их одной парой букв нельзя, поэтому не читается ничего. Что это закрывает: те же варианты, нормализованные по одному на строку (`bcftools norm -m-`).",
    "genome.acmg_assembly_crossed_personal": "Таблица ACMG на диске сопоставлена в {table}, а подключённый сейчас геномный файл — в {other}. Каждая координата в ней для этого файла сдвинута на полмиллиона оснований, поэтому как находки она не читается — ни перечисленные в ней, ни тишина между ними. `scholion acmg-scan` запишет новую таблицу по этому файлу.",
    "genome.acmg_assembly_crossed_clinvar": "Таблица ACMG на диске сопоставлена между геномом в {table} и выпуском ClinVar в {other}. Таблица, сопоставленная поперёк сборок, несёт молчаливый ноль — ничего не совпало, поэтому ничего не найдено, — и как находки не читается. `scholion acmg-scan` теперь отказывается от такой пары и запишет новую таблицу по файлу ClinVar для {table}.",
    "genome_status.file": "Файл: {path}",
    'genome_status.no_index_linear': 'Рядом с файлом нет индекса, и нет установленного инструмента, который его построит, — поэтому файл читается один раз от начала до конца, и сохраняется то, что было запрошено. Первый вопрос занимает столько, сколько один проход по файлу; следующие — мгновенны. Чтобы мгновенными были все: `bgzip` и `tabix -p vcf`, если эти инструменты доступны.',
    'limits.no_index_what': 'любой ген за пределами каталога локусов (их {n}) и всё прочее, чему нужна целая область',
    'limits.no_index_why': 'у геномного файла нет индекса, и ни один инструмент, который его строит, не установлен. Файл читается один раз от начала до конца, и этого хватает на каталожные позиции и на стоящую на них фармакогенетику — область не позиция, и перейти к ней поиском не к чему. Такой вопрос здесь отказывает, а не возвращает пустой список: пустой список читался бы как «в этом гене нет вариантов».',
    'limits.no_index_closes': 'индекс: `bgzip -c file.vcf > file.vcf.gz && tabix -p vcf file.vcf.gz`. После этого из того же файла отвечают все вопросы списка.',
    'acmg_scan.no_genome': 'Сканировать нечего: файла вариантов нет. `scholion genome-status` скажет, что лежит в геномной папке и что он из этого понял.',
    'acmg_scan.no_clinvar': 'Этот экран сопоставляет ваш файл с ClinVar, а файла ClinVar здесь нет. Это одна загрузка, и файл нужен ровно тот, что опубликован для {assembly} — сборки, в которой ваш собственный файл:\n\n    curl -L -o clinvar.vcf.gz {url}\n\nДальше `scholion acmg-scan --clinvar clinvar.vcf.gz` — или положите файл в геномную папку и запустите `scholion acmg-scan`. Наружу о вас не уходит ничего: скачивается публичный справочный файл, сопоставление идёт на этой машине.',
    'acmg_scan.assembly_mismatch': 'Ваш файл собран по {personal}, а этот файл ClinVar опубликован для {clinvar}. Скрещённые сборки не падают — они либо не находят ничего, либо совпадают с координатой, которая в другой сборке принадлежит другому основанию, и то и другое выглядит как ответ. Не просканировано ничего. Файл для вашей сборки:\n\n    curl -L -o clinvar.vcf.gz {url}',
    'acmg_scan.clinvar_assembly_unknown': 'Сборку этого файла ClinVar по нему установить не удалось, а ваш собственный файл — {assembly}. Сопоставление по позиции между двумя сборками даёт молчание или чужой вариант, поэтому не просканировано ничего. Опубликованный файл для вашей сборки свою сборку объявляет:\n\n    curl -L -o clinvar.vcf.gz {url}',
    'acmg_scan.clinvar_allele_ambiguous': 'В справочнике ClinVar есть значимый вариант, классификацию которого нельзя однозначно связать с альтернативным аллелем. Нужен справочник с классификацией отдельных аллелей для вашей сборки. Предыдущий результат сохранён; этот запуск не устанавливает отсутствие находок.',
    'genome.clinvar_table_unverified': 'Сохранённые находки ClinVar не соответствуют выбранному геному, сборке справочника или записанной таблице. Прежние данные сохранены. Перед использованием находок обновите аннотацию с соответствующим справочником.',
    'acmg_scan.clinvar_empty': 'Из этого файла ClinVar не вышло ни одного патогенного или вероятно патогенного варианта в 84 генах списка — и это свойство файла, а не чьего-либо генома: чаще всего в нём нет поля GENEINFO, то есть это аннотированная выжимка, а не опубликованный ClinVar VCF.',
    'acmg_scan.done': 'Экран прогнан: находок в генах вторичных находок ACMG — {found}, из них к разговору с врачом, а не к носительству — {yes}. Таблица лежит в {path}, её читает `scholion acmg`. Пустой результат — нормальный и скорее хороший исход: он означает, что ничего такого не нашлось в прочитанном, а не что генетических рисков нет: структурные варианты, экспансии повторов и псевдогенные области этим методом не видны.',
    'acmg_scan.no_sample_column': 'В этом файле нет колонки образца — позиции и аллели есть, а чьего-либо генотипа нет. Файл только с сайтами не может сказать, что кто-то несёт, поэтому не просканировано ничего. `scholion genome-status` скажет, что это за файл.',
    'acmg_scan.sample_not_found': 'Образец, названный в `SCHOLION_GENOME_SAMPLE` — {name}, — в этом файле отсутствует. В нём: {names}. Не просканировано ничего.',
    'acmg_scan.several_samples': 'В этом файле несколько образцов — {names} — и ни один не выбран. Трио или совместный вызов кладёт нескольких людей рядом, и чтение первой колонки просканировало бы как вас кого-то другого, возможно родственника. Не просканировано ничего. Скажите, какой образец ваш: {cmd}',
    'acmg_scan.personal_assembly_unknown': 'Сборку вашего собственного файла по нему установить не удалось — ни длин контигов, ни подписи провайдера, ни строки `##reference=`, ни индекса для пробы по данным. Сопоставлять файл неизвестной сборки с ClinVar по позиции — это тот же скрещённый прогон, только с одной пустой стороной, поэтому не просканировано ничего. Если сборка вам известна, назовите её: `SCHOLION_GENOME_ASSEMBLY=GRCh38 scholion acmg-scan` (или GRCh37).',
    'acmg_scan.no_calls.one': 'В {n} позиции списка генотип не вызван (`./.`), и строка в таблицу не вошла: no-call — это не референс и не находка, а позиция, которую файл не прочитал, и «ничего не найдено» там ничего не значит.',
    'acmg_scan.no_calls.few': 'В {n} позициях списка генотип не вызван (`./.`), и строки в таблицу не вошли: no-call — это не референс и не находка, а позиция, которую файл не прочитал, и «ничего не найдено» там ничего не значит.',
    'acmg_scan.no_calls.many': 'В {n} позициях списка генотип не вызван (`./.`), и строки в таблицу не вошли: no-call — это не референс и не находка, а позиция, которую файл не прочитал, и «ничего не найдено» там ничего не значит.',
    'acmg_scan.filtered.one': '{n} совпавшая строка несёт FILTER, отличный от PASS, и записана как `filtered`, а не решена: сам вызыватель за этот вызов не поручился, и посмотреть на позицию заново нужно раньше, чем о ней сообщать.',
    'acmg_scan.filtered.few': '{n} совпавшие строки несут FILTER, отличный от PASS, и записаны как `filtered`, а не решены: сам вызыватель за эти вызовы не поручился, и посмотреть на позиции заново нужно раньше, чем о них сообщать.',
    'acmg_scan.filtered.many': '{n} совпавших строк несут FILTER, отличный от PASS, и записаны как `filtered`, а не решены: сам вызыватель за эти вызовы не поручился, и посмотреть на позиции заново нужно раньше, чем о них сообщать.',
    'paths.region': 'любой ген за пределами каталога — запрос по целой области',
    'paths.why.needs_index': 'файл читается без индекса: один проход собрал каталожные позиции, а область — это не позиция. Открывает `bgzip` + `tabix -p vcf`.',
    'genome.refused.needs_index': 'Ген в аннотации найден, и ваш файл подключён — он просто читается БЕЗ индекса. Такой читатель делает один проход и сохраняет каталожные позиции; ген — это тысячи позиций, которых заранее никто не называл, поэтому здесь на этот вопрос не отвечают. Это не «в гене нет вариантов»: такое было бы утверждением о вас, а его никто не измерял. Что это закрывает: индекс — `bgzip -c file.vcf > file.vcf.gz && tabix -p vcf file.vcf.gz`, — после чего из того же файла отвечают все вопросы списка.',
    'limits.scope.no_index': 'У геномного файла нет индекса, и ни один инструмент, который его строит, не установлен. Файл читается один раз от начала до конца, и этого хватает на 54 каталожных локуса и на всю фармакогенетику, которая на них стоит. Чего так НЕ ответить: любой ген вне каталога и всё прочее, чему нужна целая область, — они отказывают, а не возвращают пустой список. Что это закрывает: `bgzip` + `tabix -p vcf`.',
    'genome_status.paths_head': 'Что можно спросить у этого файла, а что нельзя:',
    'genome_status.path_open': '  · {name} — открыто',
    'genome_status.path_closed': '  · {name} — закрыто: {why}',
    'paths.loci': 'каталог локусов (выверенных позиций: {n})',
    'paths.pgx': 'фармакогенетика — препарат против генотипа',
    'paths.clinvar': 'ClinVar: патогенные и вероятно патогенные находки',
    'paths.acmg': 'список вторичных находок ACMG (84 гена)',
    'paths.pgs': 'полигенные шкалы',
    'paths.why.no_genome': 'геном не подключён',
    'paths.why.input_too_narrow': 'этот вход не может нести ответ — `scholion limits` скажет, какой может',
    'paths.why.scan_not_run': 'аннотация для этого файла ещё не построена — путь читает таблицу, а таблицы нет. Шаг, который её пишет, описан в `scholion doc preparing-the-genome`.',
    'paths.why.not_sequenced': 'этот вход — чип, а не секвенированный геном: он читает позиции, которые кто-то выбрал, а ген — это участок, которого никто не выбирал. Открывает секвенированный геном (VCF).',
    'genome.refused.not_sequenced': 'Ген в аннотации найден, а подключённый вход — генотипирующий чип. Чип читает позиции, выбранные его производителем, — несколько сотен тысяч, — а ген — это участок из тысяч позиций, которых никто не выбирал, поэтому здесь на этот вопрос не отвечают. Это не «в гене нет вариантов»: никто не смотрел. Что отвечает: секвенированный геном (VCF), из которого отвечают все вопросы списка.',
    "genome_status.reader": "Чтение: {reader}",
    "genome_status.not_ready": "**Геном найден, но не готов к чтению:** {reason}",
    "genome_status.no_index": "нет индекса .tbi",
    "genome_status.assembly_unknown_actions": "Три способа установить, от дешёвого к дорогому:\n  1. **Если знаете, кто делал секвенирование** — сборка названа в их отчёте, и хватит одной переменной: `SCHOLION_GENOME_ASSEMBLY=GRCh37 scholion genome-status` (или GRCh38, или T2T-CHM13v2.0).\n  2. **Прочитать из заголовка:** `bcftools view -h {path} | grep -E '##(contig|reference)'` — `length=` рядом с chr1 отвечает сразу: 249250621 — GRCh37, 248956422 — GRCh38, 248387328 — T2T.\n  3. **Вписать контиги один раз**, чтобы файл дальше отвечал сам за себя: `bcftools reheader -f <reference>.fai {path}`.",
    "genome_status.assembly_mismatch": "**Геномный слой отключён: файл вызван относительно {found}, а каталог координат — в {want}.** Один и тот же вариант лежит в разных сборках на разных позициях: например, APOE rs429358 — это 19:44 908 684 в GRCh38 и 19:45 411 941 в GRCh37. Запрос координаты одной сборки к файлу другой попадает в другой ген, и ответ окажется неверным, не выглядя неверным.",
    "genome_status.assembly_fix": "Перевести файл в {want} (`CrossMap` или `bcftools +liftover` с chain-файлом) либо пере-вызвать варианты из выравнивания относительно этой сборки. Координаты здесь сознательно не пересчитываются на лету: тихое преобразование добавило бы ровно тот класс ошибок, ради устранения которого слой и существует. Всё вне генома — анализы, назначения, носимые — работает как обычно.",
    "genome_status.coordinates_secondary": "читается по координатам {assembly} — каталог несёт в этой сборке {have} локусов из {total}, остальные из этого файла не читаются, а не угадываются. Между сборками ничего не пересчитывается.",
    "genome_status.assembly_ok": "Сборка: {found}",
    "genome_status.assembly_unknown": "**Сборка: не установлена.** В заголовке нет ни длин контигов, ни строки `##reference`, и за концом первой хромосомы GRCh38 не нашлось ни одного варианта — значит и данные её не выдали. Ответы считаются так, будто файл в {want}; если это не так, каждый геномный ответ — про не ту позицию.",
    "genome_status.unusable_plain": "**Геномный файл лежит рядом и пока не читается:** {path} — это обычный `.vcf`. Читатели ищут по файлу позиционно, поэтому он должен быть блочно сжат и проиндексирован. Это одна команда, а не другой файл.",
    "genome_status.unusable_gzip_not_bgzip": "**Геномный файл лежит рядом и пока не читается:** {path} — он сжат обычным gzip, а не bgzip. Выглядит правильно, но `tabix` откажется с сообщением о формате, которое ничего не объясняет.",
    "genome_status.unusable_fix": "Починить так: {cmd}",
    "genome_status.unusable_truncated": "**Геномный файл лежит рядом и пока не читается:** {path} — он обрывается без завершающего блока, который bgzip всегда пишет последним, то есть оборван копированием или загрузкой, которые не дошли до конца. Из него не читается ничего: каждая позиция за обрывом ответила бы «референс». Возьмите полную копию и сравните размеры.",
    "genome_status.unusable_pass_failed": "**Геномный файл лежит рядом и до конца не прочитался:** {path} — проход по нему остановился на середине, чаще всего на повреждённом блоке. Из него не читается ничего, потому что позиция за местом сбоя ответила бы «референс».",
    "genome_status.build_index": "Собрать индекс: tabix -p vcf <файл>",
    "genome_status.no_vcf": "**Полный VCF не подключён** — геномная часть отвечает "
                            "«база не подключена».",
    "genome_status.how_to_get": "Как его получить: `scholion doc preparing-the-genome`.",
    "genome_status.gaps": "Пробелы (гены-цели без данных): {genes}",

    # ── обновления генома (свежая ClinVar против личного VCF) ────────────
    "genome_updates.not_run": "Сверка со свежей ClinVar ещё не проводилась "
                              "(genome/whats_new.json нет).",
    "genome_updates.last_checked": "**Последняя проверка:** {date}",
    "genome_updates.release": "релиз ClinVar: {release}",
    "genome_updates.new": "Новое",
    "genome_updates.changed": "Изменилось",

    # ── результат пишущей команды ────────────────────────────────────────
    "write.failed": "не выполнено",
    "write.saved": "Записано",

    # ── множественные формы ──────────────────────────────────────────────
    "count.markers.one": "{n} показатель",
    "count.markers.few": "{n} показателя",
    "count.markers.many": "{n} показателей",

    # ── 0.6.0, задача 192: контейнеры, по одному на человека ────────────
    "web.patient.pick": "Пациент",
    "web.mode.label": "Режим отображения",
    "web.mode.personal": "Личный",
    "web.mode.visit": "Приём",
    "web.mode.today": "Сегодня",
    "web.header.container_stamp": "Контейнер {id} · движок {version}",
    "web.patient.not_switched": "Пациент не переключён.",
    "container.changed_session": "Пациент сменился: этот разговор начат с контейнером {was}, а активный теперь {now}. Ничего не прочитано. Чтобы работать с {now}, начните новый разговор.",
    "tool.container_line": "Контейнер: {id}.",
    "rules.no_tool_persons_act": "инструмента нет: список, переключение, экспорт и удаление контейнеров — действия самого человека",
    "container.unknown": "На этом рабочем месте нет контейнера с ID {id}. Список — `scholion patients`.",
    "container.missing": "Папки контейнера {id} нет там, где её записало рабочее место. Вместо неё ничего не прочитано; где она была — в `scholion patients`.",
    "container.workstation_unreadable": "Файл рабочего места {path} не читается ({error}). По нечитаемому файлу контейнер не выбирается: исправьте его (это JSON) или уберите в сторону.",
    "container.changed": "Пациент сменился, пока команда работала: она началась с контейнером {was}, а активный теперь {now}. Результат не выдаётся. Перед повторным запуском проверьте состояние операции.",
    "container.identity_unreadable": "Идентификатор контейнера не читается ({error}). Восстановите исходный файл идентификатора; новый ID не создавался.",
    "import_csv.personal_profile_required": "В профиле есть демонстрационные данные или данные другого человека. Перед импортом CSV выберите пустой личный профиль. Ничего не записано и не удалено.",
    "container.env_wins": "SCHOLION_REPO_DIR или SCHOLION_PROFILE_DIR задаёт каталог данных для этой оболочки, поэтому контейнеры не используются, пока переменная задана.",
    "container.no_workstation": "На этой машине данные одного человека. Контейнер для другого добавляет `scholion init --patient`.",
    "container.bad_id": "«{id}» не может быть ID: от 3 до 32 латинских букв, цифр или дефисов.",
    "container.root_is_set": "Контейнеры уже создаются в {root}. Корень меняется в файле рабочего места, а не флагом --root.",
    "container.id_taken": "ID {id} уже есть на этом рабочем месте.",
    "container.folder_taken": "В {path} уже есть файлы. Новый контейнер начинается в пустой папке.",
    "cli.patient_needs_id": "--patient ждёт ID, например --patient p-7kq2mx. Список — `scholion patients`.",
    "cli.init_patient_id": "init --patient создаёт новый контейнер; свой ID для него ставится после --id.",
    "init.patient_root": "Контейнеры создаются в {root}.",
    "init.patient_adopted": "Каталог данных, с которым вы работали до сих пор, — контейнер {id}. Он остаётся на месте и остаётся активным.",
    "init.patient_made": "✓ новый контейнер {id}: {path}",
    "init.patient_own_id": "  Свой ID: Scholion не может проверить, что по нему нельзя узнать человека. Таблица «ID ↔ человек» хранится в клинике.",
    "init.patient_active": "  Это активный контейнер: его читает каждая команда.",
    "init.patient_next": "  Чтобы работать с ним: scholion use {id}",
    "patients.alone": "На этой машине данные одного человека: {path} (контейнер {id}).",
    "patients.no_id": "ID ещё нет, он запишется при первом сохранении",
    "patients.add_hint": "Контейнер для другого человека добавляет `scholion init --patient`.",
    "patients.h": "Контейнеров на этом рабочем месте: {n} (создаются в {root})",
    "patients.active_mark": "  ← активный",
    "patients.empty": "данных пока нет",
    "patients.gone": "папки нет",
    "use.done": "Теперь работаем с {id}{label}. Каждая команда читает этот контейнер до следующего `use`.",

    # ── CLI: что печатает команда по завершении ───────────────────────
    "init.dir_created": "✓ каталог данных: {path}",
    "init.written": "  создано: {files}",
    "init.skipped": "  уже было (не тронуто): {files} — перезаписать: --force",
    "init.demo_notice": "  Это ВЫМЫШЛЕННЫЙ человек, а не чьи-то настоящие данные.",
    "init.demo_next": "  Посмотреть:  scholion overview   ·   scholion serve",
    "init.why_sex_asked": "Два вопроса сейчас избавляют от неверного числа потом: шесть референсных интервалов (тестостерон, ферритин, креатинин, гематокрит, гемоглобин, мочевая кислота) зависят от пола, а бланки печатают строки по возрастным диапазонам. Enter — пропустить.",
    "init.ask_sex": "  пол (м / ж, Enter — пропустить): ",
    "init.ask_birth_year": "  год рождения (Enter — пропустить): ",
    "init.sex_not_recorded": "Пол и год рождения не записаны. Шесть показателей будут показаны БЕЗ референсного интервала, а не против возможно неверного — `scholion profile --sex male|female --birth-year YYYY`, когда захотите вернуть.",
    "init.next_steps": "  Дальше — что есть, то и первым:\n"
                       "     PDF анализов в папке   scholion ingest-labs \"<папка>\"\n"
                       "     список назначений      scholion add-med \"<название>\" --dose \"...\"\n"
                       "     пока ничего            scholion demo   (вымышленный человек, осмотреться)\n"
                       "  Потом:  scholion serve   открывает всё это в браузере.",
    "tools.only_for_genome": "\nВсё, что ниже, относится ТОЛЬКО к геномному треку — сборке VCF из сырых "
                             "чтений.\nАнализам, назначениям и файлу потребительского чипа ничего из "
                             "этого не нужно; приложение уже работает.",
    "skill.file_missing": "✗ файл инструкции не найден: {path}\n  Похоже, пакет собран неполно "
                          "— переустановите его.",
    "assistant.context_saved": "Контекст сохранён: {path} ({chars} символов).",
    "assistant.context_personal": "⚠️ Файл содержит персональные медицинские данные.",
    "ingest.not_ingested_header": "Файлов, из которых ничего не взято: {n} — каждый назван, с причиной:",
    "ingest.not_ingested_more": "… и ещё {n}",
    "ingest.conflict": "расхождение: {marker} за {date} — оставлено {kept}, другой бланк дал {other}",
    "ingest.repeat": "повтор: {marker} измерен дважды {day} ({first} и {second}) — `scholion lab-draw --day {day}` запишет, что было между",
    "ingest.labs_done": "Обработано файлов: {files}, точек: {points}, пропущено: {skipped}.",
    "ingest.same_day_replaced": "  · {marker}: точка {date} заменила {replaced} — один забор, одна точка; то, что было записано о нём раньше, перенесено",
    "ingest.errors_footer": "⚠ {files} — читалка упала на них с ошибкой, они названы выше; остальная папка обработана. Код выхода ненулевой, чтобы скрипт не принял это за чистый прогон.",
    "count.files_errored.one": "{n} файл",
    "count.files_errored.few": "{n} файла",
    "count.files_errored.many": "{n} файлов",
    "ingest.no_folder": "не указана папка с PDF",
    "ingest.studies_done": "Заключений всего: {total}; добавлено {added}, обновлено {updated}, "
                           "файлов просмотрено {seen}. {hint}",
    "ingest.garmin_done": "✓ Образ жизни пересобран: {metrics} метрик, диапазон {range}. "
                          "Записано в {out}",
    "ingest.garmin_backup": " (бэкап: {path})",
    "ingest.manifest_moved": "Список уже прочитанных файлов теперь лежит рядом с профилем, в {new}; "
                             "то, что было в {old}, взято с собой (перенесено: {entries}), так что "
                             "из-за переезда ничего не читается заново как новое.",

    # ── слой ассистента: доска состояния и аудит собственного кода ────
    "common.yes": "да",
    "common.no": "нет",
    "assistant.scan_core": "ядро: {files} файлов, {lines} строк",
    "assistant.scan_ingest": "подготовка данных: {files} файлов, {lines} строк",
    "assistant.scan_ingest_absent": "подготовка данных: в этой сборке нет",
    "assistant.verdict_clean": "нет обращений к языковым моделям",
    "assistant.verdict_hits": "найдены обращения — проверить",
    "assistant.engine.parsing": "разбор PDF-бланков и занесение показателей (обычный парсер, "
                                "не модель)",
    "assistant.engine.flags": "флаги отклонений по коридорам из ваших же бланков, тренды, «у "
                              "границы»",
    "assistant.engine.genome": "геном: находки ClinVar, ACMG SF, полигенные риски, слой долголетия",
    "assistant.engine.pgx": "фармакогенетика: фенотипы CPIC, звёздные аллели, HLA",
    "assistant.engine.second_opinion": "второе мнение по препарату: геном × анализы × "
                                       "взаимодействия × ClinVar",
    "assistant.engine.checklist": "чеклист следующего забора, биологический возраст, n-of-1 "
                                  "эксперименты",
    "assistant.engine.goals": "цели, дашборд движения к ним, образ жизни и состав тела",
    "assistant.adds.narrative": "связный разбор вместо таблицы: что здесь важно, а что шум",
    "assistant.adds.provenance": "объяснение, откуда взялся вывод, со ссылкой на источник",
    "assistant.adds.what_if": "ответы на «а что если» — по вашим данным, а не вообще",
    "assistant.adds.questions": "список вопросов к врачу перед приёмом",
    "assistant.adds.curated": "обновление курируемых текстов профиля (справка, фокус, цель)",
    "assistant.curated.brief": "Справка об образе жизни",
    "assistant.curated.focus": "Фокус внимания",
    "assistant.curated.goal": "Цель по показателям",
    "assistant.curated.absent": "текста нет — вкладка покажет только числа, без формулировок",
    "assistant.curated.unreadable": "файл не читается как JSON",
    "assistant.curated.stale": "появились данные новее формулировок — блоки помечены как "
                               "требующие пересмотра",
    "assistant.curated.stale_unchecked": "не удалось проверить, появились ли данные новее "
                                         "формулировок — перечитайте её, прежде чем на неё опираться",
    "assistant.ep.skill.title": "Claude-скилл",
    "assistant.ep.skill.installed": "установлен: {path}",
    "assistant.ep.skill.ready": "в проекте есть, но не установлен",
    "assistant.ep.skill.missing": "файл скилла не найден",
    "assistant.ep.skill.what": "ассистент видит инструкцию и сам вызывает нужные команды проекта",
    "assistant.ep.ouroboros.title": "Ouroboros-плагин",
    "assistant.ep.ouroboros.ready": "файл плагина в проекте: {path}",
    "assistant.ep.ouroboros.missing": "файл плагина не найден",
    "assistant.ep.ouroboros.how": "укажите путь к этому файлу в конфигурации Ouroboros "
                                  "(get_tools() → sch_*)",
    "assistant.ep.ouroboros.what": "инструменты sch_* доступны той модели, которая настроена в "
                                   "Ouroboros",
    "assistant.ep.any.title": "Любая другая модель",
    "assistant.ep.any.detail": "работает через контекст: текст со снимком состояния и списком "
                               "команд",
    "assistant.ep.any.what": "вставьте собранный текст в диалог с любой моделью — Claude, "
                             "ChatGPT, Gemini, локальной. Модель не получает доступа к машине: "
                             "она просит вас выполнить команду и разбирает вывод",
    "assistant.planned": "подключение сторонней модели по API-ключу прямо из приложения — "
                         "следующий этап; сейчас ядро принципиально не ходит в сеть за выводами",
    "assistant.disclaimer": "Ассистент не назначает и не отменяет терапию. Всё, что он "
                            "формулирует, — материал для разговора с лечащим врачом.",
    "assistant.works_without": "Приложение работает без ассистента: {answer}",
    "assistant.code_check": "Проверка кода: {scanned} — {verdict}",
    "assistant.network_lead": "Куда приложение может обратиться (только по вашей команде, и "
                              "уходит только сам запрос — не профиль и не геном):",
    "assistant.network_detail": "    название препарата — RxNorm/RxClass, для русских брендов "
                                "— переводчик; rsID — Ensembl; фармакогенетика — CPIC",
    "assistant.ingest_hosts": "  · подготовка данных, запускается вручную: {hosts}",
    "assistant.engine_does_h": "Считает код:",
    "assistant.adds_h": "Добавляет ассистент:",
    "assistant.curated_h": "Курируемые тексты:",
    "assistant.entrypoints_h": "Точки входа:",

    # ── слой ассистента: контекст для вставки в любую модель ──────────
    "assistant.ctx.rules": """ПРАВИЛА (обязательны):
1. Вы не назначаете и не отменяете терапию. Итог разбора — вопросы к врачу.
2. Числа ниже уже посчитаны локальным кодом по первичным данным. Не пересчитывайте их
   и не заменяйте «типичными» значениями: если чего-то нет, так и скажите — нет.
3. У каждого вывода указывайте источник: показатель и дату либо команду, которая его дала.
4. Коридоры нормы взяты из печатных бланков этого человека. Не подставляйте чужие нормы.
5. Отсутствие находки не равно норме: у генома есть покрытие, у анализов — давность.
""",
    "assistant.ctx.title": "# Контекст Scholion для ассистента\n",
    "assistant.ctx.collected": "Собрано: {date}. Ниже — снимок состояния, посчитанный "
                               "локальным кодом.\n",
    "assistant.ctx.personal": "⚠️ Этот текст содержит персональные медицинские данные. "
                              "Вставляйте его только туда, где вы согласны их хранить.\n",
    "assistant.ctx.connected_h": "\n## Что подключено\n",
    "assistant.ctx.markers": "— показателей в профиле: {n}\n",
    "assistant.ctx.pgx_genes": "— генов с фармакогенетикой: {n}\n",
    "assistant.ctx.genome": "— полный геном: {state}\n",
    "assistant.ctx.meds_h": "\n## Назначения\n",
    "assistant.ctx.no_meds": "— назначений в профиле нет\n",
    "assistant.ctx.med_since": "с {date}",
    "assistant.ctx.med_status": "[не текущее: {status}]",
    "assistant.ctx.ref_range": " (норма {low}–{high})",
    "assistant.ctx.ref_max": " (норма <{high})",
    "assistant.ctx.ref_min": " (норма >{low})",
    "assistant.ctx.ref_none": " (коридора в бланке нет — флага быть не должно)",
    "assistant.ctx.abnormal_h": "\n## Отклонения ({abnormal} из {total} показателей)\n",
    "assistant.ctx.abnormal_row": "— {name}: {value} {unit}{ref} · {date} · флаг {flag}\n",
    "assistant.ctx.truncated": "— … показаны первые {shown} из {total}. Полный список: python3 "
                               "-m scholion labs\n",
    "assistant.ctx.none_row": "— нет\n",
    "assistant.ctx.tests_h": "\n## Предложения анализов и неразрешённые кандидаты ({n})\n",
    "assistant.ctx.test_row": "— {suggest} — {why} [{priority}]\n",
    "assistant.ctx.focus_h": "\n## Фокус внимания\n— {title}\n",
    "assistant.ctx.commands": """
## Команды, вывод которых можно попросить у человека
python3 -m scholion overview             сводка: красные флаги, пробелы, счётчики
python3 -m scholion second-opinion       второй взгляд перед визитом к врачу
python3 -m scholion radar                индекс здоровья по системам (0–100)
python3 -m scholion labs                 разбор анализов: флаги и тренды
python3 -m scholion medications          текущая схема лечения
python3 -m scholion markers              каталог показателей и их коридоров
python3 -m scholion genome-status        подключён ли геном, что в пробелах
python3 -m scholion drug "<препарат>"    сверка препарата с фармакогенетикой
python3 -m scholion prescription "<препарат>"  проверка нового назначения
python3 -m scholion suggest-tests        что имеет смысл сдать
python3 -m scholion genome --gene <ГЕН>  поиск в полном VCF
python3 -m scholion clinvar | acmg | prs | longevity
python3 -m scholion metrics | lifestyle | goal | focus | brief
python3 -m scholion phenoage --panels    полнота панелей биовозраста
python3 src/ingest/draw_checklist.py           бланк следующего забора (ступени, пробирки)

Не выдумывайте вывод этих команд — попросите выполнить и прислать результат.
Итог разбора — не диагноз, а материал для разговора с лечащим врачом.
""",

    # ── инструменты Ouroboros: что модель читает перед вызовом ────────
    "tool.sch_check_drug_gene.description": "Сверить назначенный препарат с фармакогенетикой "
                                            "из профиля владельца "
                                            "(profile/pharmacogenomics.json: genotypes[] из "
                                            "BAM + диплотипы звёздных аллелей PyPGx в "
                                            "star_alleles, CPIC-отчёт PharmCAT в "
                                            "profile/pharmcat/). Возвращает уровень "
                                            "значимости, задействованный ген, вычисленный "
                                            "фенотип и что обсудить с врачом. Не назначение.",
    "tool.sch_check_drug_gene.param.drug": "название препарата (рус/англ)",
    "tool.sch_analyze_labs.description": "Разбор лабораторных анализов владельца: флаги "
                                         "отклонений, тренды во времени, связь с геномом. "
                                         "markers — опциональный список ключей через запятую; "
                                         "catalogue=true печатает сами ключи — каждый маркёр "
                                         "профиля с единицей и диапазоном.",
    "tool.sch_analyze_labs.param.markers": "ключи показателей через запятую, пусто = все",
    "tool.sch_suggest_tests.description": "Предложить дополнительные анализы на основе текущих "
                                          "лабораторных данных, назначений и генетических "
                                          "пробелов. Материал для обсуждения с врачом.",
    "tool.sch_genome_lookup.description": "Найти генотип любого локуса в полной геномной базе "
                                          "владельца (VCF) по rsID или гену. Координаты — из "
                                          "публичного справочника/Ensembl, генотип — из "
                                          "персонального VCF. Если база не подключена, вернёт "
                                          "статус no_genome.",
    "tool.sch_genome_lookup.param.rsid": "rsID, напр. rs4149056",
    "tool.sch_genome_lookup.param.gene": "имя гена (все его локусы)",
    "tool.sch_check_prescription.description": "ПЕРСОНАЛЬНОЕ второе мнение по препарату "
                                               "относительно данных владельца: 🧬 его геном "
                                               "(гены важные для препарата по CPIC + его "
                                               "генотипы/фенотипы), 🧪 его анализы (что "
                                               "контролировать и что уже отклонено), 🔗 его "
                                               "текущие назначения (взаимодействия). Работает "
                                               "для ЛЮБОГО препарата (распознавание через "
                                               "RxNorm, гены через CPIC по rxcui). Русские "
                                               "названия принимаются.",
    "tool.sch_check_prescription.param.drug": "название препарата (рус/англ)",
    'tool.sch_ingest_labs.description': 'Импортировать датированные лабораторные бланки и пакеты FHIR (kind=labs) либо заключения, исследования и PDF приложения CGM Lumiflex (kind=studies). Для studies сначала нужен предпросмотр, затем его точный токен подтверждения. Статистика сенсора и приблизительное чтение кривой отделены от лабораторных измерений.',
    "tool.sch_ingest_labs.param.folder": "путь к папке с PDF анализов",
    "tool.sch_health_metrics.description": "Личные показатели здоровья владельца "
                                           "(profile/metrics.json): возраст, ИМТ, сон, вес, "
                                           "шаги, активность и тренды. Для контекста «образ "
                                           "жизни».",
    "tool.sch_lifestyle.description": "Исторические данные образа жизни этого профиля — с "
                                      "того носимого устройства и весов, что его наполняли "
                                      "(profile/wearable_trends.json): ПОМЕСЯЧНЫЕ тренды "
                                      "(3-мес сглаживание) веса, ИМТ, доли жира, мышечной "
                                      "массы, VO2max, пульса покоя, ВСР, стресса, Body "
                                      "Battery, шагов, активности + сводка тренировок и балл "
                                      "формы. Учитывать в анализе метаболического риска и "
                                      "рекомендациях по нагрузке.",
    "tool.sch_clinvar_findings.param.limit": 'Максимальное число находок. Укажите 0, чтобы получить все находки.',
    "tool.sch_clinvar_findings.description": "Клинически значимые находки владельца из ClinVar "
                                             "× персональный VCF (genome/clinvar_hits.tsv, "
                                             "готовит annotate_clinvar.sh). "
                                             "Патогенные/риск-варианты, которые несёт пациент. "
                                             "Если не запускалось — вернёт not_run.",
    "tool.sch_prs.description": "Сохранённые полигенные оценки PGS Catalog с уровнем доказательности и ограничениями. Перцентиль показывает место в группе. Он не даёт вероятности болезни. Многие модели построены на европейских выборках. Учитывайте model_changed_from и validity_note. Исследовательские оценки не определяют лечение. Для сверки сначала покажите план через compare и получите согласие до передачи confirm=true.",
    "tool.sch_longevity.description": "Генетический слой долголетия владельца (LongevityMap × "
                                      "VCF, profile/longevity_findings.json): APOE ε-статус и "
                                      "хорошо изученные маркёры (FOXO3 и др.) + значимые "
                                      "носительства по генам. Литературный каталог, не оценка "
                                      "риска.",
    "tool.sch_phenoage.description": "Биологический возраст владельца (PhenoAge, Levine 2018) "
                                     "по 9 рутинным маркёрам. СТРОГО по одной панели: все "
                                     "маркёры из одного забора. Если в панели не хватает "
                                     "маркёра — инструмент НЕ считает и возвращает список "
                                     "того, что дозаказать в следующем заборе (подставлять "
                                     "значения из прошлых панелей запрещено). panel: "
                                     "'YYYY-MM', 'latest' (по умолчанию) или 'panels' — обзор "
                                     "полноты всех панелей.",
    "tool.sch_phenoage.param.panel": "YYYY-MM | latest | panels",
    "tool.sch_provenance.description": "Обратная сверка анализов: для КАЖДОЙ точки "
                                       "profile/labs.json ищется печатный бланк-источник (или "
                                       "проверяется, что это корректно посчитанная "
                                       "производная). Дополняет sch_ingest_labs/reconcile, "
                                       "которые идут в обратную сторону. Вердикт «manual» "
                                       "означает «ничем не подтверждено» — такую точку нельзя "
                                       "подавать как факт. refresh=true перечитывает все PDF "
                                       "заново (медленно).",
    "tool.sch_provenance.param.refresh": "перечитать все бланки, а не брать labs_coverage.json",
    "tool.sch_overview.description": "Главный экран этого профиля: сколько маркёров измерено, "
                                    "сколько вне нормы и в какую сторону, какие анализы "
                                    "ожидаются, что знает геномный слой. Начинайте отсюда, когда "
                                    "вопрос широкий — экран называет части, о которых стоит "
                                    "спросить дальше.",
    "tool.sch_second_opinion.description": "Одна страница к разговору с врачом: индекс здоровья "
                                          "по системам, текущие отклонения анализов, сгруппированные "
                                          "по системе, к которой относятся, фармакогенетический "
                                          "список наблюдения против имеющихся назначений и анализы, "
                                          "которые ещё имеет смысл сдать. По каждому препарату "
                                          "сказано, прочитан ли генотип или печатается общее правило. "
                                          "Вызывайте, когда человек готовится к визиту к врачу "
                                          "или просит сводку, которую можно взять на приём.",
    "tool.sch_limits.description": "НА ЧТО ЭТИ ДАННЫЕ ОТВЕТИТЬ НЕ МОГУТ и чем закрывается каждый "
                                  "пробел. Читайте прежде любого отрицательного утверждения: «ничего "
                                  "не найдено» значимо только рядом с тем, где искали. Называет "
                                  "клетку матрицы «класс входа × архитектура признака», измеренное "
                                  "покрытие и каждое утверждение, которого профиль не выдерживает.",
    "tool.sch_limits.param.bed": "true — вместо отчёта отдать гены, на которых «ничего не найдено» держаться не может, в виде BED, который лаборатория может перечитать; худший ген первым",
    "limits.exact_bed.unknown_panel": "Неизвестная панель. Выберите ACMG, РОМГ, PGX или HLA.",
    "limits.exact_bed.no_bam": "Для профиля нет доступного выравнивания.",
    "limits.exact_bed.no_index": "Нет индекса выравнивания.",
    "limits.exact_bed.no_samtools": "Для точного измерения установите samtools.",
    "limits.exact_bed.no_reference": "Не найден индексированный референс CRAM.",
    "limits.exact_bed.unreadable": "Не удалось прочитать выравнивание.",
    "limits.exact_bed.build": "Сборка выравнивания не поддерживается или отличается от сборки выбранного генома.",
    "limits.exact_bed.changed": "При измерении изменились входные файлы. Повторите экспорт.",
    "limits.exact_bed.no_regions": "Ни один выбранный участок не удалось измерить; см. причины.",
    "limits.exact_bed.result": "Измерено генов: {measured}/{total}. Участков с низким покрытием: {n}.",
    "tool.sch_limits.param.exact": "Вместе с bed: измерить точные участки с низким покрытием в выбранном выравнивании; может занять время.",
    "web.genome.exact_bed_link": "Измерить и выгрузить точные недопокрытые участки (BED)",
    "web.genome.exact_bed_note": "Основные интервалы генов ACMG, РОМГ, фармакогенетики и HLA. Измерение может занять время; неизмеренные участки перечислены в файле.",
    "tool.sch_limits.param.panel": "вместе с bed: только гены этих панелей через запятую (ACMG, PGX, HLA …); пусто — все панели",
    "limits.bed_never_computed": "покрытие для этого профиля никогда не измерялось — прогоните сначала `scholion coverage` по своему выравниванию (нужны samtools и BAM); без этого нет и списка непрочитанного",
    "limits.exact_bed_written": "BED записан: {path} (участков с низким покрытием: {n})",
    "limits.bed_written": "BED записан: {path} (генов: {n})",
    "limits.bed_no_coordinates": "таблица покрытия называет слабые гены, но не их интервалы, а координаты по имени гена здесь не выдумываются: {genes}. Перепрогоните `scholion coverage` — он их записывает",
    "limits.coverage_closes": "Запустите `scholion coverage` — нужны samtools и BAM, на выходе profile/callability.tsv.",
    "web.genome.weak_bed": "Генов, прочитанных ниже порога: {n}. «Ничего не найдено» по ним — утверждение о файле, а не о вас.",
    "web.genome.weak_bed_link": "Скачать BED для лаборатории — эти гены, худший первым",
    "tool.sch_check_drug_gene.title": "Сверить препарат с геномом",
    "tool.sch_analyze_labs.title": "Анализы и тренды",
    "tool.sch_suggest_tests.title": "Что сдать дальше",
    "tool.sch_genome_lookup.title": "Найти локус или ген",
    "tool.sch_check_prescription.title": "Второе мнение о назначении",
    "tool.sch_health_metrics.title": "Личные показатели",
    "tool.sch_lifestyle.title": "Образ жизни и носимые",
    "tool.sch_clinvar_findings.title": "Находки ClinVar",
    "tool.sch_prs.title": "Полигенные шкалы",
    "tool.sch_longevity.title": "Находки долголетия",
    "tool.sch_goal.title": "Движение к цели",
    "tool.sch_phenoage.title": "Биологический возраст (PhenoAge)",
    "tool.sch_provenance.title": "Откуда каждое значение",
    "tool.sch_ingest_labs.title": "Прочитать папку бланков",
    "tool.sch_overview.title": "Обзор профиля",
    "tool.sch_second_opinion.title": "Второй взгляд перед визитом",
    "tool.sch_limits.title": "Чего данные сказать не могут",
    "tool.sch_rules.title": "Правила безопасности для пересказа",
    "tool.sch_sources.title": "Справочные источники и их даты",
    "tool.sch_lab_draw.title": "Записать причину двух заборов в день",
    "tool.sch_marker_propose.title": "Предложить имя неизвестного маркёра",
    "tool.sch_array.title": "Состояние генотипного чипа",
    "tool.sch_flag_rate.title": "Как часто срабатывает каждый флаг",
    "tool.sch_radar.title": "Радар систем организма",
    "tool.sch_focus.title": "Текущий фокус",
    "tool.sch_focus_log.title": "Записать в журнал",
    "tool.sch_brief.title": "Сводка образа жизни",
    "tool.sch_acmg.title": "Вторичные находки ACMG",
    "tool.sch_goal_suggest.title": "Предложенные ориентиры цели",
    "tool.sch_lipid_genetics.title": "Генетика липидов",
    "tool.sch_screen.title": "Скрининг класса болезней",
    "tool.sch_system.title": "Карточка системы организма",
    "tool.sch_version.title": "Версия и доступное обновление",
    "tool.sch_update.title": "Установить новую сборку",
    "tool.sch_recompute.title": "Пересчитать то, что требуют данные",
    "tool.sch_medications.title": "Текущие назначения",
    "tool.sch_genome_status.title": "Состояние подключения генома",
    "tool.sch_selfcheck.title": "Проверка целостности профиля",
    "tool.sch_capabilities.title": "Что умеет эта сборка",
    "tool.sch_rules.description": "Правила безопасности, по которым работает этот продукт, целиком. Прочитайте их ПРЕЖДЕ, чем передавать любой ответ остальных инструментов: они говорят, как пересказывать ответы этого продукта и чего нельзя говорить об этих данных, и среди документов самого Scholion они главные. Модель, пришедшая через инструментальный интерфейс, не получает вместе с ним никакой инструкции — вот откуда она берётся.",
    "tool.sch_radar.description": "Индекс здоровья по системам организма, 0–100 каждая, с "
                                 "изменением относительно прошлого измерения и списком "
                                 "сдвинувшихся маркёров. Знаменатель — заявленная панель системы, "
                                 "а не та её часть, что оказалась измерена: система с двумя "
                                 "значениями из девяти так и говорит.",
    "tool.sch_focus_log.description": "Записать строку в журнал текущего фокуса: что было в этот день — алкоголь, ситуативный приём препарата, поздний ужин, свободная заметка. Один из четырёх пишущих инструментов, и записывать он может только то, что человек сам сейчас сказал. Не помещайте сюда вывод: журнал — это то, что читает последующий разбор, и запись, в которой уже лежит заключение, делает разбор круговым. Запись на существующую дату заменяет её; пустая запись эту дату удаляет.",
    "tool.sch_focus_log.param.date": "день, к которому относится эпизод, ГГГГ-ММ-ДД",
    "tool.sch_focus_log.param.alcohol": "что было выпито, словами человека — «бокал сухого красного», «две кружки пива». Пусто, если не было",
    "tool.sch_focus_log.param.factors": "факторы журнала «да/нет», которые были в этот день, через запятую, под именами из profile/focus.json",
    "tool.sch_focus_log.param.atenolol": "оставлен для прежних вызовов: то же, что factors=atenolol",
    "tool.sch_focus_log.param.late_meal": "true, если последний приём пищи был поздним",
    "tool.sch_focus_log.param.note": "всё остальное, что человек сказал про этот день, дословно",
    "tool.sch_focus_log.done": "Записано в журнал: {date} ({action}).",
    "tool.sch_focus.description": "Единственная задача, на которой профиль сосредоточен сейчас: "
                                 "живая метрика, путь база → сейчас → ориентир, рычаги из "
                                 "собственных данных человека и журнал эпизодов. Пусто, когда "
                                 "ничего не задано, и это законный ответ.",
    "tool.sch_brief.description": "Сводка образа жизни: живые числа с трекера и весов вместе с "
                                 "курируемыми формулировками из профиля, каждая помечена как "
                                 "свежая или устаревшая по своему интервалу наблюдения.",
    "tool.sch_acmg.description": "Вторичные находки ACMG SF v3.3 — действенный минимум по 84 "
                                "генам, с применёнными правилами вынесения (рецессивные гены — "
                                "только при биаллельности и так далее). Прямо говорит, когда скан "
                                "не запускался, а это не то же самое, что чистый результат, "
                                "— и тогда sch_recompute предлагает скан отдельным шагом.",
    "tool.sch_goal_suggest.description": "Предлагает ориентир по каждому маркёру, для которого "
                                        "хватает оснований, и говорит, откуда взято каждое число: "
                                        "клиническая ассоциация с цитатой, собственный максимум "
                                        "человека с датой и числом измерений, либо лабораторный "
                                        "коридор. Перечисляет, для чего предлагать отказался и "
                                        "почему. ТОЛЬКО ЧТЕНИЕ — ничего не записывает.",
    "tool.sch_lipid_genetics.description": "Унаследованная часть липидного профиля: носительство "
                                          "варианта потери функции PCSK9 и значение Лп(а) в одном "
                                          "ответе, потому что по отдельности каждое читается "
                                          "неверно. Несёт популяционную оговорку там, где "
                                          "носительство мало что значит, и причину, по которой "
                                          "полигенная оценка Лп(а) не заменяет её измерение.",
    "tool.sch_goal.description": "Цель, заданная в этом профиле (profile/health_goals.json): "
                                 "таблица сейчас→цель и опорные точки. ТЕКУЩИЕ значения — ЖИВЫЕ "
                                 "из единой модели (labs.json + wearable_trends.json). "
                                 "Используйте, чтобы оценить, насколько профиль приблизился к "
                                 "собственной цели и что тянет назад. Цель и мера прогресса — "
                                 "те, что записаны в этом файле; если файла нет, цель не "
                                 "задана.",

    # ── инструменты Ouroboros: что сообщает вызов ─────────────────────
    "tool.ingest_labs.done": "Обработано файлов: {files}, добавлено точек: {points}, "
                             "пропущено: {skipped}.",

    # ── вердикты и строки состояния, которые считает движок ───────────
    "disclaimer.general": "Не диагноз и не назначение. Материал для обсуждения с лечащим "
                          "врачом. Ассистент не меняет терапию (см. ASSISTANT-RULES.md).",
    "disclaimer.short": "Не диагноз. Материал для обсуждения с лечащим врачом.",
    "disclaimer.prs": "Полигенный балл — статистический прокси, не диагноз. Модели обучены "
                      "преимущественно на европейских выборках; перцентиль = позиция в "
                      "популяции, НЕ вероятность болезни. Обсуждать с врачом.",
    "common.na": "н/д",
    "phenotype.not_covered": "ген не покрыт данными пациента (нужен доп. анализ)",
    "phenotype.no_model": "нет модели фенотипа для гена — см. найденные маркеры",
    "phenotype.no_markers": "маркеры гена отсутствуют в данных пациента",
    "phenotype.normal_default": "нормальный (по умолчанию)",
    "drug.no_name": "Не указан препарат.",
    "drug.nothing_notable": "По имеющимся маркерам особенностей не выявлено.",
    "drug.nothing_notable_ask": "По имеющимся маркерам особенностей не выявлено; уточнить у врача.",
    "drug.not_found": "Препарат «{drug}» не найден ни в базе проекта, ни в международной базе "
                      "RxNorm (возможно нет сети, опечатка или узкий бренд). Впишите "
                      "международное название (INN) или обсудите с врачом/по инструкции.",
    "drug.class_unknown": "класс не определён",
    "drug.online_headline": "«{drug}» найден в международной базе RxNorm{class_note}. Прямого "
                            "фармакогенетического маркера в базе проекта нет{tail}",
    "drug.online_class_note": " (класс: {classes})",
    "drug.online_check_interactions": ". Проверил взаимодействия по классу ниже.",
    "drug.online_ask_doctor": "; оценить с врачом.",
    "interactions.no_rules": "Препарат распознан (класс: {atc}), но правил взаимодействий "
                             "именно по этому классу в базе пока нет. Оцените с врачом.",
    "interactions.unknown_drug": "Препарат не распознан ни локально, ни в международной базе. "
                                 "Проверьте написание или обсудите с врачом.",
    "prescription.class_undefined": "не определён",
    "gene.covered_by_vcf": "полная геномная база покрывает ген; фенотип по звёздным аллелям — "
                           "через PyPGx",
    "gene.needs_diplotype": "этот ген решается полным диплотипом — числом копий и фазой — и одним тег-SNP не устанавливается",
    "gene.diplotype_closes": "чем закрывается: вызов звёздных аллелей по вашим ридам (PyPGx или PharmCAT, читающие число копий) либо лабораторный фармакогенетический отчёт, называющий диплотип. Файл вариантов сам по себе этого не закрывает, каким бы полным он ни был",
    "gene.vcf_pending": "полная геномная база готовится (Трек 2) — тогда подтянутся ваши "
                        "варианты по этому гену",
    "near.no_history": "нет истории",
    "near.moved_from_baseline": "{delta} % к личной базе {baseline}",
    "bmi.under": "недостаток",
    "bmi.normal": "норма",
    "bmi.over": "избыток",
    "bmi.obese": "ожирение",
    "prs.from_a_genome_not_attached": "Посчитано {date} по файлу генома, который сейчас не "
                                      "подключён. Это сохранённые результаты, а не живое "
                                      "чтение — потому они и могут стоять рядом с пометкой "
                                      "«нет данных» у VCF, и ни то, ни другое не ошибка. "
                                      "Подключите файл, чтобы пересчитать.",
    "prs.not_computed": "Полигенные баллы ещё не рассчитаны (нет profile/prs_results.json).",
    "prs.weight_mass_low": "варианты модели в основном найдены, но несут лишь {pct} % её ВЕСА — перцентиль считался бы по другой модели, не по опубликованной",
    "prevalence.flag.abnormal": "вне референсного интервала",
    "prevalence.flag.near_limit": "внутри интервала, но у самой его границы",
    "prevalence.flag.norange": "коридора для сравнения нет",
    "prevalence.flag.threshold": "пересечён клинический порог действия",
    "prevalence.title": "**Как часто срабатывает каждый флаг** — та самая проверка, которую проект требует до любой интерпретации",
    "prevalence.how_to_read": "Флаг, помечающий почти каждый объект, не несёт информации, какой бы правдоподобной ни была его формула. Это арифметика, а не вердикт: у человека, у которого панель действительно вся ненормальна, все показатели и должны гореть, и правило, прячущее эти флаги из-за их числа, было бы хуже дефекта, который оно чинит.",
    "prevalence.row": "{what} — {hit} из {looked_at} ({pct} %)",
    "prevalence.notable": "⚠ срабатывает на {pct} % того, что смотрел — стоит спросить, описывает правило человека или линейку",
    "prevalence.none": "измерять пока нечего: лабораторные показатели не загружены",
    "prs.integrity_double": "покрытие >1 — в целевом VCF позиции посчитаны дважды (SNP+индел "
                            "на одной координате); пересоберите вход prs_genotype_sites.sh и "
                            "пересчитайте",
    "prs.category_other": "Прочее",
    "longevity.not_built": "Слой долголетия ещё не построен (нет profile/longevity_findings.json).",
    "sources.chosen_folder": "выбранная папка · {path}",
    "sources.data_h": '**Откуда данные профиля** — по строке на область, как показывает страница',
    "sources.local_folder": "локальная папка · {path}",
    "sources.labs": "Лабораторные исследования",
    "sources.medications": "Назначения врача",
    "sources.metrics": "Личные показатели здоровья",
    "sources.lifestyle": "Образ жизни (носимые устройства)",
    "sources.genome_vcf": "Полный геном (VCF)",
    "sources.clinvar": "Клинически значимые варианты",
    "sources.clinvar_origin": "международная база ClinVar (NCBI)",
    "sources.ensembl": "Координаты/аннотации rsID",
    "sources.ensembl_origin": "международная база Ensembl REST (GRCh38)",
    "sources.pgx": "Фармакогенетика ген↔препарат",
    "sources.pgx_origin": "международные руководства CPIC / PharmGKB (курируемая копия)",
    "sources.interactions": "Лекарственные взаимодействия",
    "sources.interactions_origin": "курируемая база по классам (CPIC / инструкции)",
    "sources.catalog": "Каталог локусов (координаты)",
    "sources.catalog_origin": "международная база Ensembl GRCh38",
    "sources.test_rules": "Правила предложения анализов",
    "sources.correction_routes": "Маршруты коррекции — если решение корректировать принято",
    "sources.correction_routes_origin": "Написано вручную по названным исследованиям: каждое правило уровня A или B и несёт, чем проверить; ни одно не выведено из других баз.",
    "sources.test_rules_origin": "правила проекта (курируются)",
    "radar.domain.lipids": "Липиды",
    "radar.domain.cardio": "Сердце и сосуды",
    "radar.domain.glucose": "Углеводный обмен",
    "radar.domain.inflammation": "Воспаление",
    "radar.domain.thyroid": "Щитовидная железа",
    "radar.domain.adrenals": "Надпочечники",
    "radar.domain.gonads": "Половые железы",
    "radar.domain.growth": "Ось роста",
    "radar.domain.pancreas": "Поджелудочная железа",
    "radar.domain.liver": "Печень",
    "radar.domain.micronutrients": "Витамины",
    "radar.domain.renal": "Почки",
    "radar.domain.immune": "Иммунитет",
    "radar.domain.musculoskeletal": "Опорно-двигательная система",
    "radar.domain.amino_acids": "Аминокислоты и белок",
    "system.panel_group.bcaa": "Аминокислоты с разветвлённой цепью",
    "system.panel_group.urea_cycle": "Цикл мочевины",
    "system.panel_group.methionine_cycle": "Метиониновый обмен",
    "system.panel_group.phe_tyr": "Фенилаланин → тирозин",
    "system.panel_group.sulfur": "Серосодержащие аминокислоты",
    "system.panel_labs.groups_head": "Панель по путям обмена — так её читает автор панели; маркер может стоять в двух группах",
    "system.panel_labs.group": "{label}: сдано {measured} из {total}",
    "system.panel_labs.not_measured": "не сдан",
    "system.panel_labs.display_only": "только значение: в балл не входит, выводов из него не делается",
    "system.panel_labs.companions": "смотреть вместе с: {list}",
    "system.panel_labs.possible_causes": "Справочные контексты, не установленные причины: {list}",
    "system.panel_labs.causes_head": "Общие справочные контексты — эти значения не устанавливают причину; без балла и ранжирования.",
    "system.panel_labs.companion_missing": "{name} — не сдан",
    "system.panel_labs.head": "длинная лабораторная панель системы — показывается, но помаркерно не оценивается: в балл входит одним слагаемым доля вне коридора. Измерено: {measured} из {total}",
    "system.panel_labs.ratio_printed": "{name}: {value} — как напечатано ({date})",
    "system.panel_labs.ratio_computed": "{name}: {value} — посчитано из компонентов от {date}",
    "system.panel_labs.ratio_missing": "{name}: не посчитано — не измерено: {missing}",
    "system.panel_labs.ratio_not_same_day": "{name}: не посчитано — компоненты измерены в разные дни",
    "system.panel_labs.ratio_not_computable": "{name}: не посчитано — один из компонентов равен нулю",
    "system.panel_labs.no_range": "опубликованного коридора нет; это значение, а не отклонение",
    "system.panel_labs.term": "панель входит в балл одним слагаемым: вне коридора {outside} из {judged}, слагаемое {score}/100",
    "radar.domain.fitness": "Форма",
    # ---- система как один предмет (задача 168): вопросы, корзины, причины ----
    "system.q.pending": "{gene} {rsid} назван в панели этой системы, а фраза для найденного состояния ({state}) не написана — есть ли в этом что обсудить?",
    "system.q.risk_allele": "{gene} {rsid} назван в панели, а аллель риска в ней не назван — какой аллель читать?",
    "system.q.expect": "по этому генотипу панель ожидает в {gene} {rsid} {marker} {direction}; последнее значение {value} {unit} ({date}), {position} коридора {corridor}, движение {from_value} → {to_value} — сходится ли картина?",
    "system.q.expect_gap": 'позиции панели {positions} ожидают направление по маркёру {marker}, а {marker} не сдавался ни разу — стоит ли сдать, чтобы на них ответить?',
    "system.q.moi": "{gene} рецессивный ({moi}): одна копия названного аллеля в {rsid} — носительство, а не риск; стоит ли смотреть второй аллель?",
    "system.q.gap": "маркёры панели этой системы, не сдававшиеся ни разу: {markers} — стоит ли их сдавать, решает врач",
    "system.gap_waiting": '; позиции панели, которые их ждут: {waiting}',
    "system.direction.lower": "ниже",
    "system.direction.higher": "выше",
    "system.direction.None": "в направлении, которое панель не называет",
    "system.position.below": "ниже",
    "system.position.within": "внутри",
    "system.position.above": "выше",
    "system.position.unknown": "без коридора рядом",
    "system.corridor.up_to": "до {high}",
    "system.corridor.from": "от {low}",
    "system.state.het": "одна копия названного аллеля",
    "system.state.hom": "две копии названного аллеля",
    "system.state.absent": "названный аллель не обнаружен",
    "system.state.unread": "не прочитано",
    "system.state.risk_allele_not_declared": "прочитано, аллель риска в панели не назван",
    "system.state.None": "не определено",
    "system.why.no_current_prescriptions": "текущих назначений в профиле не записано",
    "system.why.none_acts_here": "\u0412 \u043a\u0430\u0442\u0430\u043b\u043e\u0433\u0435 \u043d\u0435\u0442 \u0441\u0432\u044f\u0437\u0438 \u0442\u0435\u043a\u0443\u0449\u0438\u0445 \u043d\u0430\u0437\u043d\u0430\u0447\u0435\u043d\u0438\u0439 \u0441 \u044d\u0442\u043e\u0439 \u0441\u0438\u0441\u0442\u0435\u043c\u043e\u0439.",
    "system.why.no_target_set": "цели врача ни по одному маркёру этой системы не записано",
    "system.q.target": "{marker}: последнее значение {value} {unit} ({date}) внутри коридора {low}–{high} и {side} цели {spec}, заданной {set_by} {set_on} — стоит ли это обсудить?",
    "system.why.no_lab_half": "у этой системы нет лабораторной панели: она строится из показателей носимых устройств",
    "system.why.all_measured_no_rule": "все маркёры панели измерены недавно, и ни одно правило не сработало",
    "system.why.gaps_are_questions": "ни одно правило не сработало; маркёры панели, не сдававшиеся ни разу, стоят среди вопросов — сдавать ли их, решает врач, а не правило",
    "system.why.no_genetic_panel": "генетического списка для этой системы в сборке нет — где ничего не названо, нечему быть непрочитанным, и это утверждение о сборке, а не о человеке",
    "system.why.no_genetic_half": "у этой системы нет генетической половины по замыслу",
    "system.why.all_read": "все строки генетической половины прочитаны",
    "system.why.scan_not_run": "геном на этом профиле не читается, поэтому ничего из генетической половины прочитать нельзя",
    "system.why.no_rule_fired": "ни одно правило списка анализов не касается маркёра этой системы на этом профиле",
    "system.why.nothing_open": "\u041f\u043e \u0434\u043e\u0441\u0442\u0443\u043f\u043d\u044b\u043c \u0434\u0430\u043d\u043d\u044b\u043c \u0434\u043e\u043f\u043e\u043b\u043d\u0438\u0442\u0435\u043b\u044c\u043d\u044b\u0445 \u0432\u043e\u043f\u0440\u043e\u0441\u043e\u0432 \u043f\u043e \u044d\u0442\u043e\u0439 \u0441\u0438\u0441\u0442\u0435\u043c\u0435 \u043d\u0435\u0442.",
    "system.next.stale": "{marker}: последнее измерение {date}, больше чем {months} мес. назад",
    'system.next.coverage_context': 'Это ограничения покрытия измеренных участков, а не отсутствие генотипа в каждой позиции. Флаг основан на сравнении с файлом и внутреннем пороге покрытия, а не на клиническом требовании. Если вариант важен для вопроса врача, проверяют его позицию и качество чтения. Сам по себе этот список не требует повторного секвенирования.',
    'system.read_why.unknown': 'чтение не удалось подтвердить; подробности доступны у позиции',
    'system.read_why.other_variant_at_position': 'строка есть, но её аллели отличаются от записи каталога; нужно сверить каталог и представление варианта',
    "system.next.unread": "{gene} {rsid}: в этом файле не прочитано ({why})",
    "system.next.unread_gene": "{gene}: для этой цели не прочитан ({why})",
    "system.kind.guideline": 'руководство учитывает его при выборе препарата',
    "system.kind.pair": 'пара препарат–ген с доказательствами',
    "system.kind.mechanism": 'объясняет маркёр — измеренный эффект, правила не следует',
    "system.kind.asked_about": "клинических рекомендаций нет, ничего не следует",
    "system.kind.no_variant": 'назван, вариантов нет',
    "system.kind.unassigned": 'назван, вид связи не записан',
    "system.read_why.assumed_ref": 'строки на позиции нет — референс предполагается, а не прочитан; решает полный геном с референсными вызовами или таблица покрытия',
    "system.read_why.presumed_ref": "в полногеномном файле строки на позиции нет, и выравнивания, чтобы её прочитать, здесь нет: принято по референсу",
    "system.closes.presumed_ref": "закрывает: выравнивание (BAM) рядом с профилем — `scholion choose-genome --bam /путь/к/sample.bam`, затем `scholion recompute` дочитает позицию",
    "system.row.depth_unverified": "прочитано по файлу; глубина прочтения не верифицирована — в строке её нет, и выравнивания, чтобы её измерить, здесь нет",
    "system.row.presumed_absent": "{gene} {rsid}: аллеля риска нет — принято по референсу: строки в файле нет, выравнивание не проверялось.",
    "system.row.presumed_hom": "{gene} {rsid}: две копии названного аллеля — принято по референсу, который его несёт: строки в файле нет, выравнивание не проверялось.",
    "system.gen.state.presumed": "принято по референсу",
    "screen.and_presumed": "из непрочитанного {rows} приняты по референсу без подтверждения — закрывает выравнивание рядом с профилем",
    "system.genetics.unreadable": '{gene}: коротким чтением не читается — требует отдельного метода. {reason}',
    "system.read_why.separate_method": 'короткое чтение этот ген не читает; нужен отдельный метод',
    "system.closes.separate_method": 'закрывает это: метод, названный в пометке — MLPA, длинное чтение или анализ длины фрагмента',
    "system.panel.h": 'Позиции панели',
    "panel.title": "Панель системы «{label}» — как её описывает каталог",
    "panel.list_h": "Панели систем организма",
    "thematic.title": "Генные панели",
    "genome.literal_passport_incomplete": "Паспорт источников для чтения этой позиции неполон или содержит несогласованные данные. Генотип не установлен.",
    "reference.intergenic": "Межгенная позиция: источник не относит её к определённому гену. Близость гена не доказывает, что вариант меняет его функцию.",
    "insight.basis.title": "Источники и обновление",
    "insight.basis.fact": "Наблюдение",
    "insight.basis.knowledge": "Знание",
    "insight.basis.date": "Дата / версия",
    "insight.basis.source": "Источник",
    "insight.basis.source_unknown": "Источник не записан",
    "insight.basis.unavailable": "Исходный файл недоступен; записанные данные сохранены",
    "insight.basis.recorded": "Идентификаторы и хеши сохранены при получении данных; открытие этой справки не проверяет текущее содержимое исходных файлов.",
    "insight.basis.refresh": "Вывод пересчитывается при открытии. Подготовка генома и расчёт PGS не запускаются.",
    "thematic.reference_note": "Функции генов и известные сведения о вариантах сгруппированы по биологическим путям. Включение в панель не меняет балл Системы.",
    "thematic.reading_note": "Чтение относится к перечисленным позициям каталога. Оно не устанавливает покрытие всего гена и не исключает другие варианты.",
    "thematic.reference": "Справочник без личных данных",
    "thematic.readings": "Мои прочитанные позиции каталога",
    "thematic.genes": "Генов: {n}",
    "thematic.regions": "Областей генов: {n}",
    "thematic.positions": "Прочитано позиций каталога: {read} из {total}",
    "thematic.no_positions": "Для этого гена отдельная позиция каталога не включена. Его функция показана как справочная информация; это не отрицательный результат генетического анализа.",
    "thematic.read_gene": "Чтение участка гена и покрытие",
    "thematic.gene_reading_note": "Позиции каталога и поиск по участку гена — разные проверки. В каждой карточке можно по запросу прочитать доступные варианты и покрытие участка, в том числе для генов без выбранной позиции каталога.",
    "thematic.read_gene_command": "Чтение участка гена: scholion genome --gene {gene}",
    "gene.protein_annotation": "Изменение белка относительно референса",
    "gene.noncoding_rows": "Другие варианты в участке · {n}",
    "gene.annotation_scope": "Здесь показаны прочитанные отличия последовательности и техническая аннотация белка, а не оценка патогенности. Курируемые интерпретации вариантов и классификации ClinVar показываются отдельно. Покрытие относится к указанному транскрипту; пустой список вариантов не исключает заболевание.",
    "thematic.support": "Справка о гене и достоверность GenCC",
    "thematic.list_row": "{label} ({key}): генов в справочнике — {n}",
    "panel.list_row": "{label} ({key}): {positions}, генов, которые не читает короткое чтение: {unreadable}",
    "panel.counts": "{positions} в {genes}; с названным исследованием: {with_study}; с ожиданием к маркёру: {with_expectation}; подписано врачом: {signed}",
    "panel.source": "каталог от {updated}; у каждой строки свой источник и исследование",
    "panel.locus": "локус {hgvs}, названный аллель {allele}",
    "panel.state.het": "одна копия",
    "panel.state.hemi": "одна копия, X мужчины",
    "panel.state.hom": "две копии",
    "panel.classification": "ген–болезнь: {classification}, наследование {moi} — {disease}",
    "panel.expect": "ожидает маркёр {marker} {direction} — {note}",
    "panel.effect": "размер эффекта: {effect}",
    "panel.source_row": "источник: {source}; исследование: {study}",
    "panel.signed.clinician": "фразу сверил с источником врач {on}; внесено {curated}",
    "panel.signed.author": "фразу сверил с источником автор панели {on}, не врач; внесено {curated}",
    "panel.signed.open": "Клиническая проверка не записана; внесено {curated}",
    "panel.unreadable": "короткое чтение его не читает — {reason} (источник: {source})",
    "panel.for_clinician_note": "Эта страница описывает саму панель — знание, а не человека: ни геном, ни анализы здесь не читаются. Чтение этой панели по геному — на «Радаре» и на карточке системы.",
    "web.panel.open": "Справочник панели — без личных чтений",
    "web.panel.open_hint": "Что такое каждая позиция панели, на какое руководство или исследование она опирается и кто её подписал — знание, а не ваш геном",
    "web.second.open_card": "Карточка системы",
    "web.second.open_card_hint": "Все семь слоёв системы на одной странице: анализы, динамика, генетика, назначения, цель, что сдать, вопросы",
    "system.panel.summary": "панель целиком: {positions} — названный аллель найден в {found} ({found_genes}); не найден в {absent} ({absent_genes}); не прочитано: {unread} ({unread_genes})",
    "system.panel.kind.guideline": "учесть при выборе препарата",
    "system.panel.conclusion_h": "Генотип по системе",
    "system.panel.conclusion_note": "Интерпретация каталога для записанного генотипа",
    "system.panel.conclusion_found": "в панели {positions}; названный аллель найден в {found}: {genes}",
    "system.panel.conclusion_none_found": "ни один названный аллель панели не найден (проверено {positions})",
    "system.panel.conclusion_absent": "не носитель: {genes}",
    "system.panel.conclusion_unread": "не прочитано, {positions}: {genes}",
    "system.panel.polygenic_fold": "полигенные баллы по системе (посчитано {scored}) — открыть",
    "system.panel.compare_h": "\u0413\u0435\u043d\u0435\u0442\u0438\u0447\u0435\u0441\u043a\u0438\u0435 \u043e\u0441\u043e\u0431\u0435\u043d\u043d\u043e\u0441\u0442\u0438 \u0438 \u043f\u043e\u043a\u0430\u0437\u0430\u0442\u0435\u043b\u0438 \u0430\u043d\u0430\u043b\u0438\u0437\u043e\u0432",
    "system.panel.compare_none": "в этой панели нет доступной интерпретации связи позиций с этими измерениями; их причина здесь не определяется",
    "system.panel.compare_absent": "ожидание к {name} не применяется — аллель не носитель: {positions}",
    "system.panel.prescribing_h": "Учесть при выборе препарата",
    "system.panel.prescribing_note": "руководство называет эти позиции при выборе препарата; это не назначение, и здесь не сказано, что препарат принимается",
    "system.panel.kind.pair": "пара препарат–ген, учесть при выборе",
    "system.panel.kind.mechanism": "объясняет маркёр",
    "system.panel.kind.asked_about": "клинических рекомендаций нет",
    "system.panel.kind.no_variant": "вариантов нет",
    "system.panel.kind.unassigned": "вид связи не записан",
    "system.panel.state.het": "1 копия",
    "system.panel.state.hemi": "одна копия (X, мужчина)",
    "system.panel.state.hom": "2 копии",
    "system.panel.state.absent": "не найден",
    "system.panel.state.unread": "не прочитано",
    "system.panel.state.risk_allele_not_declared": "прочитано, аллель не назван",
    "system.panel.state.None": "не определено",
    "system.panel.expect": "ожидается {name} {direction} · сейчас {value} {unit} ({date}), {position}{movement}",
    "system.panel.expect_gap": "ожидается {name} {direction} · ни разу не сдавался",
    "system.panel.dir.lower": "↓ ниже",
    "system.panel.dir.higher": "↑ выше",
    "system.panel.pos.above": "выше коридора",
    "system.panel.pos.below": "ниже коридора",
    "system.panel.pos.within": "в коридоре",
    "system.panel.pos.unknown": "коридора нет",
    "system.panel.movement": "; {from} → {to}",
    "system.panel.question_ref": "→ вопрос врачу: №{n}",
    "system.panel.absent_h": "названный аллель не найден ({n})",
    "system.panel.unread_h": "не прочитано ({n})",
    "system.panel.checked": "проверено {positions}",
    "system.panel.link": "звено: {link}",
    "system.panel.under_load": "под нагрузкой ({test}): {reveals}",
    "system.routes.head": "Если принято решение корректировать — что генотип говорит о маршруте",
    "system.routes.layer": "Маршрут коррекции",
    "system.on_demand.head": "\u041e \u043f\u0430\u043d\u0435\u043b\u0438",
    "system.on_demand.why": "{why}",
    "system.layer.on_demand_genetics": "Позиции панели",
    "labs.genetics_of": "генетика этого показателя — {n}",
    "system.row.local_note": "местное мнение, не повышение доказательности ({by}, {on})",
    "system.row.local_note_by.clinician": "врач",
    "system.row.local_note_by.owner": "владелец",
    "system.genetics.groups": "групп: {n}, каждая печатается одной строкой и раскрывается в свои позиции",
    "labs.genetics_line": "генетика этого показателя: {positions}",
    "web.gen.col_row": "Ген / позиция",
    "web.panel.gene_hint": 'Открыть чтение и справку для {gene}',
    "web.gen.col_level": "Доказательность A–E",
    "web.gen.col_state": "Состояние",
    "web.gen.col_link": "Звено",
    "web.gen.col_what": "Что это значит",
    "web.gen.group_base": "Из базы «ген — болезнь»: {n}",
    "web.gen.table_hint": "Строка раскрывается в карточку.",
    "system.gen.state.finding": "находка",
    "system.gen.state.carrier": "носительство",
    "system.gen.state.unread": "не прочитано",
    "system.gen.state.clear": "ничего не найдено",
    "system.routes.caveat": "\u041d\u0435\u043e\u0431\u0445\u043e\u0434\u0438\u043c\u043e\u0441\u0442\u044c \u043a\u043e\u0440\u0440\u0435\u043a\u0446\u0438\u0438 \u043e\u043f\u0440\u0435\u0434\u0435\u043b\u044f\u0435\u0442 \u0432\u0440\u0430\u0447. \u041c\u0430\u0440\u0448\u0440\u0443\u0442\u044b \u043d\u0435 \u0440\u0430\u043d\u0436\u0438\u0440\u043e\u0432\u0430\u043d\u044b. \u0414\u043b\u044f \u043a\u0430\u0436\u0434\u043e\u0433\u043e \u043e\u0431\u043e\u0441\u043d\u043e\u0432\u0430\u043d\u043d\u043e\u0433\u043e \u043c\u0430\u0440\u0448\u0440\u0443\u0442\u0430 \u0443\u043a\u0430\u0437\u0430\u043d\u0430 \u043f\u0440\u043e\u0432\u0435\u0440\u043a\u0430 \u0440\u0435\u0437\u0443\u043b\u044c\u0442\u0430\u0442\u0430; \u043f\u0440\u043e\u0431\u0435\u043b\u044b \u0434\u043e\u043a\u0430\u0437\u0430\u0442\u0435\u043b\u044c\u043d\u043e\u0441\u0442\u0438 \u0438 \u0447\u0442\u0435\u043d\u0438\u044f \u043f\u043e\u043a\u0430\u0437\u0430\u043d\u044b \u043e\u0442\u0434\u0435\u043b\u044c\u043d\u043e.",
    "system.routes.no_rule": "Если принято решение корректировать: в этой сборке нет обоснованной применимой интерпретации для выбора маршрута. Это не доказывает отсутствие генетического влияния.",
    "system.routes.withheld_count": "Интерпретаций маршрута без достаточного основания: {n}",
    "system.routes.unobserved_count": "Правил маршрута не оценено из-за непроверенной здесь генетической зависимости: {n}",
    "system.routes.unobserved_reason": "В этой панели требуемое генетическое чтение не проверено. Оно может быть непрочитанным или находиться в другой панели; это не отрицательный результат по генотипу.",
    "system.routes.unavailable": "Обоснованная интерпретация недоступна",
    "system.routes.withheld.level_below_b": "Интерпретации маршрута нет: уровень доказательности ниже B.",
    "system.routes.withheld.route_basis": "Интерпретации маршрута нет: отсутствует собственная ссылка на первоисточник или механизм.",
    "system.routes.withheld.recheck_basis": "Интерпретации маршрута нет: у срока повторной проверки и критерия изменения отсутствует собственная ссылка на первоисточник или механизм.",
    "system.routes.recheck": "проверить: {marker} через {weeks} — {change}",
    "system.routes.on": "по чему сработало: {markers}",
    "system.routes.positions": "позиции за этим: {positions}",
    "system.routes.source": "источник: {source}",
    "system.panel.route_head": "путь поступления: {list}",
    "system.panel.route.matters": "важен",
    "system.panel.route.bypassed": "не важен",
    "system.panel.route.sharper": "важнее",
    "system.panel.route_basis.source": "по источнику",
    "system.panel.route_basis.mechanism": "механистический вывод, а не измеренное сравнение",
    "system.row.not_finding_kind": 'печатается, не находка — вид связи: {kind}',
    "system.row.needs_confirmation": 'сигнал для подтверждения, не находка',
    "system.row.needs_confirmation_text": 'В вашем файле ({input}) виден редкий вариант в {gene}, позиция {rsid}. Чипы часто показывают редкие варианты, которых на самом деле нет: для BRCA1/2 подтвердились лишь около 4 из 100 таких результатов. Прежде чем что-то значить, вариант должен быть подтверждён секвенированием в клинической лаборатории.',
    "system.hyp.count": "Исследовательские гипотезы (C–D): {hyp}; позиции с неизвестным влиянием варианта (E): {values}. Справочная биология видна; гипотезы отделены от находок.",
    "system.hyp.head": "Интерпретации C–E: гипотезы и ограничения доказательности",
    "system.hyp.row": "{gene} {rsid} — уровень {level} ({short}), гипотеза: {said}",
    "system.hyp.no_sentence": "фразы для этого генотипа нет (не прочитано или не написано)",
    "system.hyp.value_e": "{gene} {rsid} — уровень E: {genotype}; влияние варианта не установлено; справочная функция гена отделена",
    "system.hyp.part.why_this_level": "почему такой уровень: {value}",
    "system.hyp.part.mechanism": "механизм: {value}",
    "system.hyp.part.effect": "эффект: {value}",
    "system.hyp.part.population": "популяция: {value}",
    "system.hyp.part.study": "исследование: {value}",
    "system.hyp.part.replication": "воспроизведение: {value}",
    "system.hyp.part.would_confirm": "что подтвердит: {value}",
    "system.hyp.part.would_refute": "что опровергнет: {value}",
    "system.hyp.part.source": "источник: {value}",
    "system.hyp.missing": "ещё не написано: {parts}",
    "system.hyp.name.reported": "что описано для этого генотипа",
    "system.hyp.name.mechanism": "механизм",
    "system.row.mechanism": "Механизм: {text}",
    "system.hyp.name.effect": "эффект",
    "system.hyp.name.population": "популяция",
    "system.hyp.name.replication": "воспроизведение",
    "system.hyp.name.would_confirm": "что подтвердит",
    "system.hyp.name.would_refute": "что опровергнет",
    "system.hyp.rule": "Интерпретации C/D сопровождаются уровнем доверия, источником и пробелами доказательности. На E влияние варианта не установлено. Функция гена сама по себе не устанавливает персональный эффект варианта.",
    "web.hyp.short": "интерпретация с доверием {level}; пояснения и источники — в подробностях",
    "web.hyp.value_e": "уровень E: влияние варианта неизвестно; функция гена отделена",
    "web.hyp.head": "Гипотеза, уровень {level}:",
    "system.row.level": "уровень {level} ({short})",
    "system.row.level_none": "уровень доверия ещё не присвоен",
    "system.row.not_finding_level": "автоматическая клиническая находка не установлена при этом уровне доверия",
    "system.row.ladder": "генотипы от базового к верхнему: {rungs}",
    "system.genetics.levels": "уровни доказательности позиций: {levels}; без уровня пока: {none}",
    "evidence.title": "Уровни доказательности A–E",
    "evidence.row": "**{level}** — {short}. {full} {says}",
    "evidence.boundary": "Доступные интерпретации показаны на всех уровнях A–E с доверием, источниками и ограничениями. Автоматические клинические находки требуют уровней {levels} и полного основания. Врач оценивает выводы в клиническом контексте.",
    "evidence.more": "Полная страница: `scholion doc evidence-levels`.",
    "evidence.unavailable": "В этой сборке нет легенды уровней доказательности.",
    "evidence.level_chip": "уровень {level}: {short}",
    "system.next.unread_group": "не прочитано для этой цели: {genes} — {why}: {names}",
    "system.read_why.clinvar_not_run": 'варианты файла по этому гену не прогнаны через ClinVar',
    "system.read_why.clinvar_unavailable": 'аннотацию ClinVar открыть не удалось',
    "system.read_why.clinvar_not_ready": 'аннотация ClinVar не готова',
    "system.read_why.coverage_gene_not_in_table": "таблицы покрытия для этого гена рядом с профилем нет — насколько прочитаны его основания, не измерялось",
    "system.read_why.coverage_low": "основания прочитаны, но слишком мелко, чтобы «не найдено» здесь что-то значило",
    "system.read_why.clinvar_input_too_narrow": "через ClinVar прошёл файл с узким срезом генома, и этот ген из него не читался",
    "system.closes.clinvar_input_too_narrow": "закрывает: разметка полного файла по ClinVar — шаг из `scholion doc preparing-the-genome`",
    "system.row.file_says_clear": "файл этот ген прочитал, патогенных вариантов в нём нет; глубина прочтения не измерена — её измеряет выравнивание (BAM)",
    "system.row.file_says_found": "файл этот ген прочитал, и в нём {variants}; глубина прочтения не измерена — её измеряет выравнивание (BAM)",
    "system.row.file_says_carrier": "файл этот ген прочитал, в нём одна копия рецессивного варианта; глубина прочтения не измерена — её измеряет выравнивание (BAM)",
    "system.read_why.coverage_unavailable": "таблицу покрытия не удалось прочитать",
    "system.read_why.coverage_not_measured": 'насколько прочитаны его основания, никто не измерял',
    "system.read_why.coverage_weak": 'его основания прочитаны слишком мелко, чтобы решать',
    "system.read_why.coverage_unmeasured": 'его покрытия нет в таблице',
    "system.read_why.coverage_absent": 'гена нет в таблице покрытия',
    "system.read_why.position_not_resolved": 'позицию не удалось разрешить в этой сборке',
    "system.read_why.genotype_not_comparable": 'аллели в файле несопоставимы с каталожными',
    "system.read_why.no_row": 'строки на позиции нет, и референс это или пробел — неизвестно',
    "system.closes.clinvar_not_run": 'закрывает это: аннотация файла по ClinVar — шаг из `scholion doc preparing-the-genome`',
    "system.closes.coverage_gene_not_in_table": "закрывает: таблица покрытия, посчитанная по этому списку генов, — та, что есть у профиля, считалась по другому, более короткому списку",
    'system.closes.coverage_low': 'Проверить нужные позиции и качество их чтения в имеющихся данных; дополнительные исследования обсуждать только при нерешённом клиническом вопросе.',
    "system.closes.coverage_not_measured": 'закрывает это: таблица покрытия, посчитанная из BAM — шаг называет `scholion limits`',
    "system.closes.coverage_weak": 'закрывает это: более глубокое чтение этих генов — целевая панель или пересеквенирование',
    "system.closes.coverage_unmeasured": 'закрывает это: таблица покрытия, посчитанная из BAM — шаг называет `scholion limits`',
    'system.next.coverage': '{gene}: измеренный участок — {pct} % оснований на ≥{depth}×; медиана сопоставимых участков файла: {median} %',
    # полигенный слой системы (задача 178): баллы рядом со списком, никогда — в вердикте
    "system.polygenic.title": "Частая вариация (полигенные баллы)",
    "system.polygenic.line": "моделей, которые карта относит к этой системе: {mapped}; посчитано на этом профиле: {scored}; надёжных на 80-м процентиле и выше: {high}",
    "system.polygenic.row": "{label}: перцентиль {percentile} — {reliable}",
    "system.polygenic.reliable": "надёжно",
    "system.polygenic.unreliable": "недостаточно надёжно, чтобы читать — почему, сказано в примечании",
    "system.polygenic.detail": "{pgs_id}; доказательность: {evidence}",
    "system.polygenic.model_changed": "закреплённая модель сменилась с {previous}: прежние процентили не на этой шкале",
    "system.polygenic.unscored": "модели, отнесённые к этой системе и не посчитанные на этом профиле: {traits}",
    "system.polygenic.caveat": "процентиль — это место внутри референсной панели, по большей части европейской, и это не вероятность; балл стоит рядом с вердиктом и никогда внутри него, и никогда внутри индекса 0–100",
    "system.polygenic.no_scores": "полигенные баллы на этом профиле не посчитаны — они считаются из полного генома (`scholion doc preparing-the-genome`), никогда из позиций чипа",
    "system.polygenic.no_map": "ни одна закреплённая полигенная модель не относится к этой системе",
    "system.q.polygenic": "полигенный балл по «{label}» ({pgs_id}) имеет перцентиль {percentile} в референсной панели, по большей части европейской, и процентиль — не вероятность — стоит ли обсуждать скрининг?",
    "system.next.full_genome": "{input} — полный геном закрыл бы для этой системы: {what} (как его подготовить: `scholion doc preparing-the-genome`)",
    "system.next.full_genome_genes": "{genes} списка, не прочитанных здесь",
    "system.next.full_genome_scores": "полигенные баллы, отнесённые к ней ({n}), которые считаются из полного генома и никогда из позиций чипа",
    "system.input.none": "геном не подключён",
    "system.input.array": "подключённый файл — генотипирующий чип",
    "system.input.exome": "подключённый файл — экзом",
    "system.input.narrow": "подключённый файл — не полный геном ({profile})",
    # карточка системы — семь слоёв, один блок
    "system.title": "Система: {label}",
    "system.unknown": "такой системы нет: «{key}» — системы: {systems}",
    "system.register.patient": "регистр пациента",
    "system.register.clinician": "регистр врача",
    "system.register.toggle": "регистр",
    "system.layer.labs": "Лаборатория сейчас",
    "system.layer.dynamics": "Динамика",
    "system.layer.genetics": "Генетика системы",
    "system.layer.medications": "Назначения, связанные с системой",
    "system.layer.target": "Цель, заданная врачом",
    "system.layer.tests": "Что сдать",
    "system.layer.questions": "Вопросы к врачу",
    "system.layer.next": "Следующие шаги",
    "system.level.good": "в норме",
    "system.level.warning": "внимание",
    "system.level.critical": "вне нормы",
    "system.level.nodata": "нет данных",
    "system.labs.line": "{score}/100 ({level}) — маркёров измерено: {measured} из {total}",
    "system.labs.nodata": "ни один маркёр панели не измерен — маркёров в панели: {total}",
    "system.labs.absent": "лабораторной панели нет: система строится из носимых метрик",
    "system.labs.missing": "не записаны в этом профиле: {markers}",
    "system.labs.stale": "давние данные, с тех пор не повторялись: {markers}",
    "system.dynamics.line": "{prev} → {score} ({delta}) против {date}, по маркёрам с более ранней точкой: {compared}",
    "system.dynamics.moved": "{name}: {from_value} → {to_value} {unit}",
    "system.dynamics.no_previous": "более раннего измерения для сравнения нет",
    "system.dynamics.absent": "лабораторной панели для сравнения нет",
    "system.genetics.composed": "база {source} {version} — генов: {base_genes}, из них прочитано: {read_genes}; позиций курируемой панели: {positions}, из них прочитано: {read_positions}; находок: {findings}, носительств: {carriers}, ждут фразы: {pending}",
    "system.genetics.not_composed": "генетического списка для этой системы в сборке нет — {why}",
    "system.genetics.signature_author": "позиций, чью фразу сверил с источником автор панели, а врач не сверял: {n} (сверено {date})",
    "system.genetics.signature_open": "строк без записанной клинической проверки: {n}",
    "system.genetics.withheld": "попаданий удержано, потому что утверждение Limited, Disputed или Refuted: {n}",
    "system.genetics.excluded": "вычеркнуто из базы врачом, с источником: {genes}",
    "system.genetics.refused": "строк, отброшенных гейтом, посчитано: {n}",
    "system.mode.monogenic": "моногенный",
    "system.mode.common_variant": "частый вариант",
    "system.mode.pgx": "фармакогенетический",
    "system.mode.unknown": "режим не указан",
    "system.row.gene": "{gene} — {mode}; {classifications}; наследование {moi}",
    "system.row.position": "{gene} {rsid} — {mode}; {state}",
    "system.row.finding": "находок: {n}",
    "system.row.carrier": "носительство — одна копия в рецессивном гене, не находка о собственном риске",
    "system.row.pending": "фраза ещё не написана",
    "system.row.signature_author": "фразу сверил с источником автор панели {date} — не врач",
    "system.row.signature_clinician": "фразу сверил с источником врач {date}",
    "system.row.signature_open": "Клиническая проверка не записана",
    "system.row.unread": "не прочитано ({why})",
    "system.row.genotype": "генотип {genotype} ({confidence}, глубина {depth})",
    "system.row.assertion": "{disease} — {classification}, {moi}; {submitter}, {date}",
    "system.row.patient_withheld": "строк прочитано без замечаний, показаны только в регистре врача: {n}",
    "system.meds.row": "{name} {dose} — через класс: {classes}",
    "system.meds.unmapped": "\u0421\u0438\u0441\u0442\u0435\u043c\u0430 \u0432\u043b\u0438\u044f\u043d\u0438\u044f \u043d\u0435 \u043e\u043f\u0440\u0435\u0434\u0435\u043b\u0435\u043d\u0430 (\u043a\u043b\u0430\u0441\u0441 \u0440\u0430\u0441\u043f\u043e\u0437\u043d\u0430\u043d): {names}",
    "system.meds.unclassified": "\u041a\u043b\u0430\u0441\u0441 \u043d\u0430\u0437\u043d\u0430\u0447\u0435\u043d\u0438\u044f \u043d\u0435 \u0440\u0430\u0441\u043f\u043e\u0437\u043d\u0430\u043d: {names}",
    "system.target.row": "{name}: {spec} {unit} — задал(а) {set_by} {set_on}; сейчас {value} ({date}), {side} цели",
    "system.target.no_value": "{name}: {spec} {unit} — задал(а) {set_by} {set_on}; ещё не измерялся",
    "system.target.within": "внутри",
    "system.target.unassessed": "недостаточно данных для оценки достижения",
    "system.next.lab": "сдать",
    "system.next.genome": "что прочитать в геноме",
    "system.next.ask": "спросить врача",
    "system.ring.genetics": "генов прочитано: {read} из {total}",
    "system.ring.genetics_none": "генетическая половина: {status}",
    "system.ring.labs": "маркёров измерено: {measured} из {total}",
    "system.open": "открыть карточку системы",
    "system.of_marker": "система: {label}",
    "system.of_gene": "назван в системах: {systems}",
    "system.of_gene_none": "не назван ни в одной генетической половине систем",
    "system.acts_on": "Связанные Системы: {systems}",
    "system.acts_on_none": "Связи с Системами пока не размечены ({status})",
    "system.print": "напечатать эту систему",
    "systems.title": "Системы организма",
    "systems.labs": "{score}/100, измерено {measured} из {total}",
    "systems.genetics.composed": "генетическая половина из базы ({version}): генов {n}, написанных позиций {positions}, прочитано {read}, не прочитано {unread}",
    "systems.genetics.not_composed": "генетического списка в сборке нет",
    "systems.genetics.no_half": "генетической половины нет по замыслу",
    "systems.acting": "назначений, действующих здесь: {n}",
    "systems.polygenic": "полигенные: посчитано {scored} из {mapped}",
    "systems.hint": "одна система карточкой: `scholion system КЛЮЧ`, с `--register clinician` — плотная версия",
    "lifestyle.metric.Weight": "Вес",
    "lifestyle.metric.BodyFat": "Жир",
    "lifestyle.metric.MuscleMass": "Мышцы",
    "lifestyle.metric.VO2Max": "Форма (VO₂max)",
    "lifestyle.metric.IntensityMinutesDaily": "Активность",
    "lifestyle.metric.StepsDaily": "Шаги",
    "lifestyle.metric.HRV": "Восстановление (ВСР)",
    "lifestyle.metric.BodyBatteryHigh": "Body Battery",
    "lifestyle.metric.RestingHeartRate": "Пульс покоя",
    "brief.no_marker": "[нет маркёра {key}]",
    "brief.no_metric": "[нет метрики {key}]",
    "brief.no_data": "нет данных",
    "brief.ref_range": " (реф {low}–{high})",
    "brief.ref_max": " (реф до {high})",
    "brief.ref_min": " (реф от {low})",
    "brief.goal_now": "{now} → цель {target}",
    "brief.section_other": "Прочее",
    "brief.not_available": "профиль не содержит profile/lifestyle_brief.json — справка ещё не "
                           "составлена",
    "focus.direction.up": "вверх",
    "focus.direction.down": "вниз",
    "focus.direction.flat": "на месте",
    "focus.bedtime_share": "за {nights} экспорта уложился в порог {share} % раз, среднее засыпание {clock}",
    "focus.awake_mean": "за {nights} экспорта бодрствование в постели в среднем {mean} мин",
    "focus.journal_not_ready": "журнал ведётся {nights}; чтобы развести алкоголь и фактор «{factor}», "
                               "нужно хотя бы по {need} эпизодов каждого вида (сейчас {a} и "
                               "{b})",
    "focus.journal_split": "алкоголь без фактора «{factor}» {a} мин, алкоголь с фактором «{factor}» {b} мин "
                           "(разница {delta})",
    "focus.not_set_reason": "профиль не содержит profile/focus.json — фокус не задан",

    # ── обратная сверка: точка профиля против бланка-источника ────────
    "provenance.expr.homa_ir": "инсулин × глюкоза / 22,5",
    "provenance.expr.atherogenic_index": "(ОХ − ЛПВП) / ЛПВП",
    "provenance.expr.free_androgen_index": "тестостерон / ГСПГ × 100",
    "provenance.expr.ag_ratio": "альбумин / (общий белок − альбумин)",
    "provenance.expr.non_hdl": "ОХ − ЛПВП",
    "provenance.expr.ldl": "Фридвальд: ОХ − ЛПВП − ТГ/2,2",
    "provenance.expr.omega6_omega3_ratio": "омега-6 / омега-3",
    "provenance.expr.aa_ratio_phe_tyr": "Фен / Тир",
    "provenance.expr.aa_ratio_hyp_pro": "Гидроксипролин / пролин",
    "provenance.expr.aa_ratio_gly_ser": "Гли / Сер",
    "provenance.expr.aa_ratio_gln_glu": "Глн / Глу",
    "provenance.expr.aa_ratio_glu_gln": "Глу / Глн",
    "provenance.expr.aa_ratio_met_hcy": "Мет / гомоцистеин",
    "provenance.expr.aa_ratio_aaba_leu": "α-АМК / Лей",
    "provenance.expr.aa_ratio_kyn_trp": "кинуренин / Трп",
    "provenance.expr.aa_ratio_trp_lnaa": "триптофан / (лейцин + изолейцин + валин + фенилаланин + тирозин)",
    "system.state.hemi": "одна копия названного аллеля (единственная X мужчины)",
    "system.row.presumed_hemi": "{gene} {rsid}: названный аллель на единственной X мужчины — принято по референсу, который его несёт: строки в файле нет, выравнивание не проверялось.",
    "system.read_why.sex_unknown_on_x": "позиция на X-хромосоме, где у мужчины одна копия, а у женщины две; пол в профиле не указан, поэтому прочтение не определить",
    "system.read_why.het_on_male_x": "на единственной X мужчины вызваны два разных аллеля — артефакт вызова, а не прочтение",
    "system.row.ladder_refused": "лестница по генотипам для этой позиции не установлена (автор панели) — значение показано без вывода",
    "system.row.two_variants": "{gene}: больше одного разного патогенного варианта в гене, болезнь которого требует двух копий, — клинически значимый результат, если они лежат на разных копиях; по коротким ридам этого не определить, решает фазирование (или обследование родителей).",
    "system.carrier_class.silent": "{gene}: носительство одной копии — не признак болезни; показывается отдельно, без красного флага (автор панели).",
    "system.carrier_class.possible_effect": "{gene}: носительство с возможным собственным клиническим эффектом — при цистинурии у носителей экскреция цистина повышена (автор панели).",
    "system.carrier_class.word.pathogenic": "патогенный",
    "system.carrier_class.word.likely_pathogenic": "вероятно патогенный",
    "provenance.expr.aa_fischer_ratio": "(Лей + Иле + Вал) / (Фен + Тир)",
    "provenance.expr.urea_creatinine_ratio": "мочевина / креатинин (обе в ммоль/л)",
    "provenance.expr.urine_cystine_creatinine_ratio": "цистин мочи / креатинин мочи × 1000",
    "provenance.expr.urine_plasma_cystine_ratio": "цистин мочи / цистин плазмы",
    "provenance.expr.urine_plasma_lysine_ratio": "лизин мочи / лизин плазмы",
    "provenance.no_labs": "labs.json пуст или не найден",
    "provenance.no_coverage": "нет profile/labs_coverage.json — запустите reconcile (или "
                              "provenance --refresh)",
    "provenance.alt_form": "в бланках этого месяца {values}; у маркёра задан приоритетный "
                           "метод ({prefer}) — значение с него",
    "provenance.conflict": "бланк(и) дают {values}, в профиле {value}",
    "labs.review_refresh": "Обновите сверку с исходными бланками. До проверки сравнение приостановлено.",
    "labs.review_unit": "Единицы не совпадают. Сверьте результат и единицы с бланком до сравнения.",
    "labs.proof_bound": "У результата со знаком возможны разные оценки относительно границы.",
    "labs.proof_comment_only": "Подпись лаборатории сохранена отдельно. Числовая оценка недоступна.",
    "labs.proof_separate_scale": "Измерение подтверждено в отдельной шкале. Общие границы к нему не применяются.",
    "labs.proof_unverified": "Не удалось проверить файл или указанную страницу.",
    "labs.proof_row": "Бланк найден. Не удалось однозначно связать строку с показателем и датой забора.",
    "labs.proof_conflict": "В бланке разные результаты или не подтверждена принадлежность страницы. Проверьте оригинал.",
    "labs.proof_missing_unit": "В строке нет единицы измерения. Сравнение приостановлено.",
    "labs.proof_contradictory_unit": "Единицы в двух языковых версиях различаются. Сравнение приостановлено.",
    "labs.proof_unit": "Единицу или шкалу подтвердить не удалось.",
    "labs.proof_result": "Число или знак не совпадают с сохранённым результатом.",
    "labs.proof_method": "Метод или материал пробы не совпадает.",
    "labs.proof_pages": "Результат найден на других страницах.",
    "labs.proof_different_reference": "Результат подтверждён. Сохранённые границы или категория расходятся с бланком.",
    "labs.proof_posture": "Результат подтверждён. Для выбора границ нужно знать, был ли забор в покое или после ходьбы.",
    "labs.proof_time": "Результат подтверждён. Для выбора диапазона нужно время забора.",
    "labs.proof_ratio": "Для свободного ПСА лаборатория не даёт отдельной нормы и указывает на отношение свободного ПСА к общему.",
    "labs.proof_ratio_value": "На том же бланке это отношение составляет {value}%.",
    "labs.proof_note": "В строке указано «см. комментарий». Привязать правило сравнения к этому результату не удалось.",
    "labs.proof_chart": "Бланк отсылает к графику. Границы для этого результата подтвердить не удалось.",
    "labs.proof_qualitative": "В бланке указано «отсутствуют». Результат дан числом, шкала баллов не приведена.",
    "labs.proof_recommended": "Лаборатория приводит рекомендуемый диапазон. Как границы нормы он не используется.",
    "labs.proof_unsigned": "У пограничного значения нет знака сравнения.",
    "labs.proof_threshold": "На бланке дано только одно условие. Полная шкала не указана.",
    "labs.proof_morning": "Утро",
    "labs.proof_evening": "Вечер",
    "labs.proof_walking": "При ходьбе",
    "labs.proof_adult": "Взрослые",
    "labs.proof_companion": "Шкала напечатана в комментарии к этой пробе на отдельном листе.",
    "labs.proof_possible_categories": "С учётом знака результата возможны категории",
    "labs.proof_number_matches": "Дата, строка и число совпадают.",
    "labs.proof_competing_reports": "Два бланка одного забора расходятся. Сохранённое значение оставлено для истории. Сравнение приостановлено.",
    "labs.review_conflict": "Два бланка одного забора расходятся. Сохранённое значение оставлено для истории. Сравнение приостановлено.",
    "labs.table.title": "Отдельные результаты из бланков",
    "labs.table.flow": "Иммунофенотипирование лимфоцитов",
    "labs.table.micro": "Исследование микробных маркеров",
    "labs.table.lactate": "Лактат",
    "labs.table.mchc": "Средняя концентрация гемоглобина в эритроцитах (MCHC)",
    "labs.table.unit": "На бланке нет единицы измерения. Число и интервал сохранены как напечатано. В динамике и расчётах не участвуют.",
    "labs.table.scale": "Проверьте единицу в лаборатории. Масштаб результата и интервала не согласуется с указанной единицей. Пересчёт и сравнение приостановлены.",
    "labs.table.draw": "Дата забора не подтверждена. Показаны строки исходного отчёта без включения в динамику и расчёты.",
    "labs.table.discrepancy": "Возможная ошибка в бланке. {column} · напечатанный итог {printed}, сумма строк {sum}.",
    "labs.table.reference_text": "Ориентир на бланке",
    "labs.table.result_text": "Результат",
    "labs.table.balance": "Баланс",
    "labs.table.label": "Показатель",
    "labs.table.phenotype": "Иммунофенотипы из заключения",
    "labs.table.added": "Отдельно сохранено строк из бланков — {n}",
    "labs.table.preview": "Отдельно будут сохранены строки из бланков — {n}",
    "labs.table.restricted": "Только для просмотра. Подтверждение записи не означает, что результат можно использовать для расчётов.",
    "labs.first_result_review": "Возможная ошибка в бланке. При расхождении выбран первый результат. Откройте подробности импорта для сверки.",
    "labs.first_result": "Возможная ошибка лаборатории. В одном бланке указаны разные результаты. Для импорта выбрано первое значение — {first}. Другие значения — {others}. Уточните результат в лаборатории. До уточнения сравнение с нормой приостановлено.",
    "labs.proof_multiple_results": "На одной странице для этого забора указаны разные результаты. Требуется уточнение.",
    "labs.proof_rest": "В покое",
    "labs.proof_up_to": "до {high}",
    "labs.proof_compare_norange": "знак результата не позволяет сравнить однозначно",
    "labs.proof_compare_low": "ниже",
    "labs.proof_compare_ok": "в пределах",
    "labs.proof_compare_high": "выше",
    "labs.proof_group": "Результат подтверждён. Для выбора границ нужно уточнить группу на бланке.",
    "labs.proof_no_interval": "Результат подтверждён. Однозначно выбрать интервал не удалось.",
    "labs.proof_category": "Категория по шкале бланка",
    "labs.proof_comment": "Комментарий лаборатории",
    "labs.review_file_only": "Бланк найден. Сам результат на указанных страницах подтвердить не удалось. Сравнение приостановлено.",
    "labs.review_unverified": "Ссылку на бланк проверить не удалось. Сравнение приостановлено.",
    "labs.review_reference": "Не удалось подтвердить, какой интервал подходит для этого результата. Сравнение с нормой пропущено.",
    "labs.review_bound": "В бланке указан только предел измерения. По нему нельзя определить, входит ли результат в интервал.",
    "labs.review_methods": "Методы расчёта различаются или указаны не везде. Общая динамика не показана.",
    "labs.renal_creatinine": "СКФ по креатинину (CKD-EPI)",
    "labs.renal_cystatin": "СКФ по цистатину C (CKD-EPI)",
    "labs.renal_combined": "СКФ по креатинину и цистатину C (CKD-EPI)",
    "labs.renal_unspecified": "СКФ (CKD-EPI). Вариант формулы не указан.",
    "provenance.file_only": "файл совпадает, подтвердить само измерение по указанным страницам не удалось",
    "provenance.no_form": "сверка не смогла привязать результат к бланку",
    "provenance.derived_skipped": "не применимо (условие формулы)",
    "provenance.derived_mismatch": "в профиле {value}, по сопоставимым компонентам получается {expected} ({expr})",
    "provenance.derived_nothing": "нет однозначно сопоставимых результатов для {missing}",
    "provenance.derived_orphan": "индекс не удалось привязать к бланку и найти сопоставимые результаты для {missing}",
    "provenance.derived_orphan_partial": " (есть только {present})",
    "provenance.title": "# Обратная сверка: точка профиля → бланк-источник",
    "provenance.total": "Всего точек: **{n}**",
    "provenance.count_form": "- ✅ подтверждено бланком: {n}",
    "provenance.count_alt_form": "- ✅ второй метод того же забора (приоритетный бланк): {n}",
    "provenance.count_derived_ok": "- ✅ производный индекс сходится с компонентами: {n}",
    "provenance.count_manual": "- ⚪ осталось привязать к бланку: {n}",
    "provenance.count_conflict": "- 🔴 конфликт с бланком: {n}",
    "provenance.count_derived_bad": "- 🔴 производный индекс не выводится: {n}",
    "provenance.count_derived_orphan": "- 🔴 индекс требует сверки с бланком и проверки компонентов: {n}",
    "provenance.defects_header": "## 🔴 Дефекты (требуют решения)",
    "provenance.unverified_header": "## ⚪ Результаты для сверки с бланками ({n})",

    # ── пишущие команды и заметки в каталоге данных ───────────────────
    "store.brief_absent": "справки об образе жизни в профиле нет",
    "store.brief_no_block": "в справке нет блока «{id}»",
    "store.genome_file_not_found": "файла нет: {path}",
    "recompute.why.no_cram_decoder": "для чтения CRAM требуется samtools или pysam",
    "genome.bam_check.no_cram_decoder": "для чтения CRAM требуется samtools или pysam",
    "prs.population.reason.no_cram_decoder": "для чтения CRAM требуется samtools или pysam",
    "alignment.cram_tools": "Для чтения CRAM нужен samtools или pysam.",
    "alignment.cram_unreadable": "Не удалось прочитать CRAM. Проверьте индекс и соответствующий файлу локальный референс FASTA.",
    "store.genome_not_a_bam": "«{path}» — не выравнивание: выравнивание это .bam или .cram. Ничего не записано.",
    "store.reference_not_indexed": "рядом с «{path}» нет файла .fai, а без него FASTA пропускает каждый читатель этого пути — значит, запись была бы настройкой, которую программа потом молча игнорирует. Индекс делает `samtools faidx <путь>`; ничего не записано.",
    "store.genome_not_a_vcf": "это не .vcf.gz: {path}",
    "store.unknown_source": "неизвестный источник",
    "store.folder_not_found": "папка не найдена: {path}",
    "store.sources_purpose": "Где лежит каждый источник сырых данных: выбранные папки (`scholion set-folder`) и, на верхнем уровне, названные файлы генома (`scholion choose-genome`) — сами чтения, выравнивание, с которого они вызваны, и референс, против которого они вызваны. Персональное: пути на этой машине.",
    "store.need_day_and_context": "нужен день и хотя бы одно из --reason / --between",
    "store.no_repeat_that_day": "ни у одного показателя за {day} нет двух замеров — объяснять нечего",
    "store.unknown_ancestry": "«{value}» — эта сборка не знает такой референсной популяции. Принимаются: {accepted}. Перцентиль — это место внутри популяции, поэтому нераспознанное название не меньшая ошибка, чем её отсутствие.",
    "store.unknown_sex": "«{value}» не распознано как пол. От него зависит десяток референсных интервалов, поэтому нераспознанное значение отклоняется, а не записывается, чтобы потом читаться как «не задано».",
    "store.no_labs": "в профиле пока нет лабораторной истории",
    "store.date_not_a_date": "«{date}» — не дата. Точка датируется в одном из видов: {accepted} — последний, когда в один день два забора и бланк напечатал время.",
    "store.resolution_mixed": "  · {marker}: этот период уже есть в ряду в другом разрешении — {dates}. Одно измерение стоит дважды; решите, которое из них точка.",
    "store.need_marker_date": "нужны marker и date",
    "redact.no_file": "файла {path} нет",
    "redact.no_patterns": "Файла .personal_patterns нет, поэтому убраны только структурные классы — фамилия и номер образца остались, потому что здесь их никто не знает. Заведите файл (он вне git): printf '%s\n' 'Фамилия' 'НОМЕР-ОБРАЗЦА' 'mail@example.com' > .personal_patterns",
    "redact.title": "**Вычищенный текст**",
    "redact.replaced": "Заменено: {what}.",
    "redact.replaced_none": "Ни одно правило не сработало. Это не справка о чистоте — смотрите ниже.",
    "redact.notices_head": "**Чего инструмент НЕ тронул, потому что решать не ему:**",
    "redact.notice_genotype": "токенов вида генотипа — {n}. rsID, аллели и звёздочные аллели — это ваш геном, и они же обычно предмет самого сообщения об ошибке: решите по каждому.",
    "redact.notice_measurement": "чисел с единицей рядом — {n}. Это ваши результаты.",
    "redact.footer": "Прочитайте текст ниже перед публикацией. Инструмент не отличит лабораторное значение от номера версии, а issue публична с секунды создания.",
    "limits.prs_both_closes": "Скор сняли с доверия две причины, и только одна в вашей власти: генотипирование позиций модели из BAM (src/ingest/prs_genotype_sites.sh) закрывает часть про покрытие и оставляет остальное как есть — причина выше про модель, а не про прочтение.",
    "limits.prs_model_why": "Скор снят с доверия по валидности самой модели, а не по прочтению.",
    "limits.prs_measured_closes": "Закрывать нечего: величина, которую оценивает модель, "
                                  "измерена у вас напрямую — {name} {value} {unit} ({date}). "
                                  "Измерение сильнее перцентиля, посчитанного по вариантам; "
                                  "скор к нему ничего не добавляет.",
    "limits.prs_model_closes": "Вашими данными это не закрывается — ограничение в модели, а не в прочтении. Помогла бы только другая модель, а там, где признак измеряется напрямую, ответ даёт само измерение.",
    "limits.interval_basis_locus": "измерено по локусам генов с полем, а не по кодирующей последовательности: небольшой провал внутри крупного гена почти не двигает это число, а именно про такой провал его обычно и спрашивают",
    "limits.bed_nothing_weak": "все гены панели прочитаны выше порога — перечитывать нечего",
    "limits.bed_track": "гены, прочитанные ниже {pct}% оснований на 10x — интервалы суть {basis}, а не кодирующая последовательность",
    "limits.interval_basis_unknown": "по чему измерены эти проценты — не записано; по кодирующей последовательности и по локусу целиком это разные величины, и разница не мала",
    "limits.coverage_unknown": "Покрытие вашего генома ни разу не измерялось, поэтому «ничего не найдено» в гене не отличить от «не прочитано».",
    "limits.coverage_what": "Ни на один отрицательный геномный вывод нельзя опереться.",
    "limits.no_genome_what": "О геноме нельзя сказать ничего.",
    "limits.assembly_what": "О геноме сказать нельзя ничего: файл в сборке {found}.",
    "limits.assembly_why": "Каталог координат написан в {want}, а файл вызван относительно {found}. Каждый локус искался бы не на своей позиции, поэтому геномный слой отключён, а не допущен к ответу.",
    "limits.assembly_closes": "Перевести файл в {want} (CrossMap или bcftools +liftover с chain-файлом) либо пере-вызвать варианты из выравнивания относительно этой сборки.",
    "limits.assembly_unknown_what": "Сборка геномного файла не установлена.",
    "limits.assembly_unknown_why": "Её не выдали ни заголовок, ни данные: нет длин контигов, нет `##reference`, и за концом первой хромосомы GRCh38 вариантов не нашлось. Ответы считаются так, будто файл в {want}; если это не так, каждый из них — про не ту позицию, и выглядеть неверным он не будет.",
    "limits.assembly_unknown_closes": "Выставить `SCHOLION_GENOME_ASSEMBLY` в ту сборку, что названа в отчёте о секвенировании (GRCh37 · GRCh38 · T2T-CHM13v2.0) — это всё лечение, одна строка. Если никто не помнит, прочитать из файла: `bcftools view -h <file> | grep '##contig' | head -1`, где chr1 на 249250621 — GRCh37, а 248956422 — GRCh38. Чтобы закрыть навсегда: `bcftools reheader -f <reference>.fai <file>`.",
    "limits.no_genome_why": "VCF не подключён: любой геномный ответ был бы про отсутствие файла, а не про вас.",
    "limits.no_genome_closes": "Что закрывает: VCF из собственных ридов либо выгрузка из лаборатории. Путь описан в `scholion doc preparing-the-genome`.",
    "limits.weak_gene_what": "Отрицательный результат по {gene} — не утверждение.",
    "limits.weak_gene_why": "Достаточно глубоко для решения о гетерозиготе (>=10x) прочитано лишь {pct} % оснований гена; остальное не прочитано, а непрочитанное основание даёт то же «находок нет», что и чистое.",
    "limits.weak_gene_closes": "Более глубокое секвенирование либо прицельный анализ {gene} — под него недопокрытые участки выгружаются в BED.",
    "limits.gene_not_read_what": "Фармакогенетический фенотип {gene} не определён.",
    "limits.gene_not_read_why": "Маркёры гена не прочитаны.",
    "limits.gene_not_read_closes": "См. основание выше: там названы позиции и способ их прогенотипировать.",
    "limits.no_corridor_what.one": "{n} показатель печатается без референсного коридора, а значит и без флага.",
    "limits.no_corridor_what.few": "{n} показателя печатаются без референсного коридора, а значит и без флага.",
    "limits.no_corridor_what.many": "{n} показателей печатаются без референсного коридора, а значит и без флага.",
    "limits.no_corridor_why": "Ни ваш бланк, ни словарь не дают границ для: {markers}. Показать их против чужого коридора было бы хуже, чем без флага.",
    "limits.no_corridor_closes": "Внесите коридор со своего бланка: `add-lab <показатель> <дата> <значение> --unit ... --ref-low ... --ref-high ...`.",
    "limits.no_labs_what": "О лабораторном слое нельзя сказать ничего.",
    "limits.no_labs_why": "В профиле нет ни одного показателя.",
    "limits.no_labs_closes": "`import-labs panel.csv` для целой панели или `add-lab` для одного значения; папка PDF — через `ingest-labs`.",
    "limits.prs_what": "Процентиль по «{trait}» снят с доверия.",
    "limits.prs_why": "Вызвано лишь {pct} % вариантов модели — процентиль на таком входе это число без популяции за ним.",
    "limits.prs_closes": "Прогенотипируйте позиции модели из BAM (src/ingest/prs_genotype_sites.sh) либо возьмите модель с лучшим покрытием.",
    "limits.no_sex_what": "Референсные интервалы, зависящие от пола, не показываются.",
    "limits.no_sex_why": "У десятка маркеров — гемоглобин, ферритин, креатинин, тестостерон и другие — коридор разный у мужчины и у женщины. Применить чужой значит напечатать ложную анемию и ложно-нормальный тестостерон, поэтому при неизвестном поле коридор не показывается, а не угадывается.",
    "limits.no_sex_closes": "Скажите, какой: `scholion profile --sex male|female`, или вкладка «Профиль».",
    "limits.no_birth_what": "Возрастные строки бланка не читаются, и возраст не показывается.",
    "limits.no_birth_why": "Многие бланки задают коридор по возрастным диапазонам. Без года рождения такую строку нельзя ни подтвердить, ни исключить, поэтому маркер приходит вовсе без коридора — а без коридора здесь ничто не называется отклонением.",
    "limits.no_birth_closes": "`scholion profile --birth-year 1985`, или вкладка «Профиль».",
    "limits.no_height_what": "Нет индекса массы тела.",
    "limits.no_height_why": "Он считается из роста и веса, а рост не записан.",
    "limits.no_height_closes": "`scholion profile --height-cm 178`, или вкладка «Профиль».",
    "limits.no_weight_what": "Индекса массы тела по-прежнему нет: рост записан, а вес — нет.",
    "limits.no_weight_why": "Вес — это ряд, а не постоянный факт, поэтому он не часть профиля: это измерение, и индекс считается по последнему из них.",
    "limits.no_weight_closes": "`scholion add-metric weight 2026-08-24 78.4`, или вкладка «Профиль».",
    "limits.no_ancestry_what": "Полигенные перцентили считаются против референсной панели ПО УМОЛЧАНИЮ.",
    "limits.no_ancestry_why": "Перцентиль — это место внутри популяции, а какая популяция подходит этому геному, ещё не определено. Против чужой панели это не ваше место — поэтому каждый напечатанный до тех пор перцентиль называет панель, по которой посчитан.",
    "limits.no_ancestry_closes": "Это шаг подготовки генома, а не вопрос к вам: `python3 src/ingest/ancestry_check.py` сравнивает несколько сотен ваших генотипов с пятью панелями 1000 Genomes и пишет ответ рядом с профилем. Оттуда он и берётся — называть суперпопуляцию никого не просят, потому что своей никто не знает.",
    "limits.no_wearable_answer_what": "Там, где одно и то же измерили два прибора, ни один ответ не входит в вывод.",
    "limits.no_wearable_answer_why": "Часы и браслет измеряют сон и пульс покоя по-разному. Пока никто не назван, приложение показывает оба и не делает вывода ни по одному: усреднить их значит выдать смену прибора за перемену в вас.",
    "limits.no_wearable_answer_closes": "Назовите: `scholion profile --wearable garmin|whoop`. Если не носите — скажите об этом: `--wearable {none}`, и больше не спросят.",
    "limits.no_meds_what": "О взаимодействиях и контроль-анализах нельзя сказать ничего.",
    "limits.no_meds_why": "Список назначений пуст, поэтому «взаимодействий не найдено» означало бы «ничего не сравнивалось».",
    "limits.no_meds_closes": "`add-med` на каждый принимаемый препарат, с дозой.",
    "limits.no_wearables_what": "О сне, нагрузке и тренде пульса покоя нельзя сказать ничего.",
    "limits.no_wearables_why": "Выгрузка носимого устройства не загружена.",
    "limits.no_wearables_closes": "`ingest-garmin <папка выгрузки>`; Apple Health идёт тем же слоем.",
    "limits.title": "**Что по этим данным сказать нельзя**",
    "limits.scope.title": "**На какой класс вопросов эти данные отвечают**",
    "limits.scope.input_wgs": "Вход: полный геном — прочитаны все базы, до которых дошло секвенирование, поэтому считаются и отдельные варианты, и полигенные шкалы.",
    "limits.scope.input_array": "на входе генотипирующий чип {vendor} — {markers} выбранных позиций, не геном",
    "limits.scope.array_monogenic": "НЕ поддерживается. У чипа есть зонд на считанные известные варианты гена и больше ни на что, поэтому «патогенных вариантов не найдено» означает лишь, что отрицательны эти несколько зондов. Положительный результат — повод назначить подтверждающий тест, а не находка: измеренная предсказательная ценность чипа по редким патогенным вариантам низка (BMJ 2021: 4,2 % для BRCA1/2; Moscarello 2019: 40 % присланных на подтверждение вариантов ложные).",
    "limits.scope.array_oligogenic": "частично. Распространённые фармакогенетические tag-SNP есть на большинстве чипов и вызываются надёжно; звёздные аллели, которым нужно число копий или фаза (CYP2D6), с массива не разрешаются вовсе.",
    "limits.scope.array_polygenic": "частично. Полигенные шкалы во многом строились на данных чипов, так что это архитектура, которой чип подходит лучше всего — с той же оговоркой про происхождение, что и у любой шкалы.",
    "limits.scope.input_none": "Вход: геномного файла нет. Всё ниже к геному не относится — только к анализам, назначениям и носимым.",
    "limits.scope.input_wrong_build": "Вход: геномный файл в сборке {found}, каталог — в другой; геномный слой отключён. Всё, что ниже про геном, недоступно, пока файл не переведён; анализы, назначения и носимые работают как обычно.",
    "limits.scope.monogenic": "Моногенные признаки (решает один вариант): ClinVar и слой вторичных находок ACMG. Положительная находка — повод для клинического теста, а не замена ему; крупные делеции короткими чтениями не вызываются вовсе.",
    "limits.scope.oligogenic": "Олигогенные признаки (основной вклад несут единицы вариантов): частично — курируемые локусы читаются, взаимодействие между ними не моделируется.",
    "limits.scope.polygenic": "Полигенные признаки (много вариантов, каждый слабый): шкала плюс то, что реально измерено в анализах. Там, где есть прямое измерение, оно перевешивает шкалу, а шкала снимается с доверия, а не оспаривается.",
    "limits.scope.heritability": "Перцентиль — не вероятность, и наследственность объясняет лишь часть разброса любого из этих признаков; остальное — среда, поведение и случай. Доля разная у разных признаков и редко составляет бо́льшую половину.",
    "limits.none": "Все слои, о которых система знает, на месте и читаются. Это не обещание полноты ответов — это утверждение, что не пропало ничего из того, что эта проверка умеет искать.",
    "limits.coverage_line": "Покрытие: измерено генов {genes}, в среднем {mean} % оснований на >=10x; панель {standard} — {acmg_genes} генов на {acmg_pct} %.",
    "limits.coverage_weak_line": "Ниже 90 %: {genes}.",
    "limits.considered_closes": "подключение {tool} ({license}) — {url}; в собственных "
                                "заметках сборки назван рассмотренным и не взятым",
    "limits.considered_no_reason": "причина, по которой он не взят, не записана",
    "limits.closes_label": "закрывается",
    "limits.summary": "{count} ограничений, у {closable} названо, чем закрыть.",
    "import.row": "строка {row}",
    "import.dry_ok": "файл чистый: импортировалось бы {rows}. Ничего не записано — это был пробный прогон.",
    "import.written": "импортировано: {rows}",
    "import.markers": "Показатели: {markers}",
    "import_csv.empty": "в файле нет строки заголовка",
    "import_csv.missing_columns": "не хватает обязательных колонок: {columns}. Найденный заголовок: {seen}. Ожидаются: marker, date, value и по желанию unit, ref_low, ref_high, note.",
    "import_csv.need_marker_date": "нет показателя или нет даты",
    "import_csv.value_not_number": "значение «{value}» не число",
    "import_csv.unknown_marker": "такого показателя нет. Возможно: {did_you_mean}",
    "import_csv.bad_unit": "единица «{unit}» этому показателю не подходит; принимаются: {accepted}",
    "import_csv.file_not_found": "файла {path} нет",
    "import_csv.unreadable": "{path} не открывается как текст UTF-8: {error}",
    "import_csv.nothing_written.one": "{n} строка не прошла — НИЧЕГО не записано. Файл импортируется целиком или никак: половина панели в профиле выглядит как целая.",
    "import_csv.nothing_written.few": "{n} строки не прошли — НИЧЕГО не записано. Файл импортируется целиком или никак: половина панели в профиле выглядит как целая.",
    "import_csv.nothing_written.many": "{n} строк не прошли — НИЧЕГО не записано. Файл импортируется целиком или никак: половина панели в профиле выглядит как целая.",
    "import_csv.write_failed": "строка {row} прошла проверку и упала на записи: {detail}. Дальше импорт не пошёл.",
    "store.marker_unknown": "показателя «{marker}» нет, а молчаливое создание — ровно то, из-за чего один анализ превращается в два ряда под двумя написаниями; ничего не записано. Возможно: {did_you_mean}. Чтобы завести осознанно, передайте --new вместе с единицей.",
    "store.no_candidates": "похожего достаточно близко не нашлось",
    "store.need_metric_date": "нужны metric и date",
    "store.lab_bound": "Сохранён предел {sign}{value}. Для замены на точное число укажите --confirm-exact.",
    "web.labs.confirm_exact": "Заменить результат со знаком неравенства точным значением {value}?",
    "ingest.outcomes": "Числовые результаты — новых {points_added}, обновлено {points_updated}, без изменений {points_unchanged}. Остальные результаты — новых {observations_added}, обновлено {observations_updated}, без изменений {observations_unchanged}. Из обновлённых изменились только сведения об источнике или пробе у {metadata_updated}.",
    "store.value_not_number": "value должно быть числом",
    "store.unit_not_accepted": "единица «{unit}» этому показателю не подходит, а значение в чужой единице сравнивается с порогами другой шкалы — ничего не записано. Показатель {marker} принимает: {accepted}.",
    "store.unit_required": "новому ряду нужна единица: без неё число не с чем сравнивать, а догадка «наверное, обычная» — ровно то, ради чего эта проверка и стоит. Показатель {marker} принимает: {accepted}.",
    "store.need_name": "нужно name",
    "store.no_medications_file": "medications.json не найден",
    "store.need_date": "нужна дата",
    "store.focus_unknown_factor": "в журнале нет фактора {factors}; объявлены: {known} (profile/focus.json → focus.journal.fields)",
    "store.focus_log_what": "Журнал эпизодов для фокуса внимания. ЛИЧНОЕ.",
    "store.demo_occupied": "в каталоге есть данные без пометки synthetic — похоже на настоящий "
                           "профиль; демо туда не пишу (нужен --force)",
    "subject.unknown": "«{value}» \u2014 не тот, кому могут принадлежать данные в этом проекте, а измерение без указанного человека читается как собственное, ради чего это поле и заведено. Ничего не записано. Допустимо: {accepted}.",
    "subject.owner": "вы",
    "subject.demo": "вымышленный человек демонстрации",
    "subject.reference": "опубликованный референсный образец \u2014 другой человек",
    "subject.unattributed": "не указано",
    "subject.demo_erased": "Демонстрационный профиль стёрт: он описывал вымышленного человека, а это ваше собственное измерение \u2014 два человека в одном профиле дают выводы ни о ком. Удалено: {files}. Демонстрация генерируется, поэтому `scholion init --demo --dir <папка>` соберёт её заново ровно такой же.",
    "subject.genome_not_ours": "геном в {path} принадлежит {who}, а в этом профиле данные {whose}. Из него ничего не читается: генотип одного человека рядом с лабораторной историей другого даёт выводы ни о ком.",
    "subject.genome_fix": "держите его в отдельном профиле: `scholion init --dir <папка>`, затем `SCHOLION_PROFILE_DIR=<папка> SCHOLION_GENOME_DIR=<папка с геномом> scholion genome-status`",
    "subject.genome_note_unreadable": "рядом с геномом в {path} лежит {note}, и этот файл не читается. Именно он говорит, чей это геном, и пишется он только рядом с геномом, который не принадлежит этому профилю, \u2014 поэтому из генома ничего не читается, пока этот файл снова не прочитается.",
    "subject.genome_note_unreadable_fix": "исправьте или восстановите {note} \u2014 его пишет `src/tools/fetch_demo_genome.py` рядом со скачанным референсным геномом; рядом с вашим собственным геномом такого файла нет",
    "subject.profile_holds": "чьи данные: {who}",
    "genome_status.engine_unknown": "SCHOLION_GENOME_ENGINE выставлен в «{value}», а этот проект умеет читать так: {accepted}. Ничего не прочитано: незамеченный пин даёт прогон через читателя, которого никто не просил, — ровно то, ради чего пин и заведён.",
    "genome_status.engine_missing": "в SCHOLION_GENOME_ENGINE названо «{value}», а здесь этого нет. Ничего не прочитано — молча перейти на другого читателя значит ответить не на тот вопрос, который задали.",
    "genome_status.assembly_from_signature": "сборка установлена по подписи самого провайдера ({provider}), а не измерена по файлу: {why}.",
    "genome_status.assembly_from_reference_line": "сборка взята из строки `##reference=` — это путь, который кто-то написал и, возможно, уже не имеет: {detail}",
    "genome_status.engine_pinned": "читатель: {engine} (закреплён через SCHOLION_GENOME_ENGINE)",
    "store.templates_missing": "шаблоны не найдены: {path} (пакет собран неполно)",
    "store.slot_external": "{slot}/ (внешнее хранилище)",
    "layout.readme.raw": """# raw — то, что пришло извне

Бланки анализов, выгрузки приборов, сырые чтения, референсные базы.
**Здесь ничего не переписывается, только добавляется.** Источник, который
правят, перестаёт быть источником: становится неоткуда узнать, что разбор
был неверным.

Приложение сюда не пишет и читает только по явной команде.

- `lab/` — бланки и отчёты лаборатории (PDF, DOCX)
- `sequencing/` — FASTQ, BAM и индексы
- `wearables/` — выгрузки Garmin, Apple Health, CGM
- `reference/` — референсный геном, снимки ClinVar

Каталог может лежать на другом диске: `profile/sources.json`, ключ `raw`.
""",
    "layout.readme.raw_lab": """# Бланки анализов и отчёты лаборатории

PDF и DOCX как пришли. Разбор кладётся в `profile/`, оригинал остаётся здесь.
""",
    "layout.readme.raw_sequencing": """# Сырые данные секвенирования

FASTQ, BAM и индексы. Десятки гигабайт — обычное дело; каталог рассчитан на внешний диск.
""",
    "layout.readme.raw_wearables": """# Выгрузки носимых устройств

Архивы Garmin, экспорт Apple Health, скриншоты CGM — как отдал прибор.
""",
    "layout.readme.raw_reference": """# Референсные базы

Геном сравнения, снимки ClinVar и прочее, что скачано из публичных источников.
""",
    "layout.readme.work": """# work — промежуточное

**Этот каталог можно удалить целиком.** Это определение, а не пожелание:
всё отсюда обязано пересчитываться командой. Файл, который нельзя
восстановить, лежит не здесь — ему место в `raw/` или `profile/`.

Здесь же `cache/` — ответы публичных справочников.

Каталог может лежать на другом диске: `profile/sources.json`, ключ `work`.
""",
    "layout.readme.archive": """# archive — что было раньше

Снятые версии файлов профиля. Код под версией и так лежит в git; смысл
архива только в `profile/`, который в git не попадёт никогда.

Складывать сюда по одному снимку на осмысленное изменение, а не по
снимку на каждое сохранение: одиннадцать версий одного файла подряд
невозможно читать, и разбирать их потом никто не станет.
""",

    # ── почему ген важен для класса препаратов ────────────────────────
    "gene_why.statin": "риск миопатии зависит от транспортёра SLCO1B1",
    "gene_why.anticoagulant_vka": "чувствительность к варфарину (VKORC1/CYP2C9)",
    "gene_why.antiplatelet_p2y12": "активация клопидогрела зависит от CYP2C19",
    "gene_why.ppi": "метаболизм ИПП зависит от CYP2C19",
    "gene_why.thiopurine": "токсичность тиопуринов зависит от TPMT/NUDT15",
    "gene_why.opioid_codeine": "активация кодеина/трамадола зависит от CYP2D6",

    # ── биологический возраст (PhenoAge) ──────────────────────────────
    "phenoage.marker.albumin": "альбумин",
    "phenoage.marker.creatinine": "креатинин",
    "phenoage.marker.glucose": "глюкоза",
    "phenoage.marker.crp": "СРБ высокочувствительный (hs-CRP)",
    "phenoage.marker.lymph": "лимфоциты, %",
    "phenoage.marker.mcv": "MCV (ОАК)",
    "phenoage.marker.rdw": "RDW (ОАК)",
    "phenoage.marker.alp": "щелочная фосфатаза",
    "phenoage.marker.wbc": "лейкоциты (ОАК)",
    "phenoage.unit.albumin": "г/л",
    "phenoage.unit.creatinine": "мкмоль/л",
    "phenoage.unit.glucose": "ммоль/л",
    "phenoage.unit.crp": "мг/л",
    "phenoage.unit.lymph": "%",
    "phenoage.unit.mcv": "fL",
    "phenoage.unit.rdw": "%",
    "phenoage.unit.alp": "Ед/л",
    "phenoage.unit.wbc": "10⁹/л",
    "phenoage.draw_unknown": "Дата забора неизвестна: одного месяца недостаточно, чтобы подтвердить общий забор девяти показателей. Восстановите даты забора перед расчётом PhenoAge; сохранённые значения не изменены.",
    "phenoage.rule": "PhenoAge считается только по полной панели одного забора; подстановка "
                     "значений из других месяцев запрещена.",
    "phenoage.no_data": "В profile/labs.json нет данных.",
    "phenoage.incomplete": "Панель {panel}: PhenoAge посчитать нельзя — нет {n} из 9 маркёров. "
                           "Подставлять их из прошлых панелей запрещено; дозаказать в "
                           "следующем заборе.",
    "phenoage.implausible": "PhenoAge не посчитан: {markers} похожи на другую единицу, чем ждёт формула — проверьте единицу на бланке. Неверная единица даёт уверенно неверный возраст.",
    "phenoage.compute_failed": "PhenoAge не посчитан: входные данные не дали корректного результата (скорее всего значение в неожиданной единице).",
    "phenoage.no_age": "Неизвестен возраст: добавьте birth_date в profile/metrics.json.",
    "phenoage.history_header": """# История биологического возраста (PhenoAge)

> Только полные панели: все 9 маркёров одного забора.

| Дата | Хроно | PhenoAge | Δ | Риск-10л |
|---|---|---|---|---|
""",
    "phenoage.panels_title": "## PhenoAge — полнота панелей",
    "phenoage.panels_lead": "Считаем только по панелям, где все 9 маркёров из одного забора.",
    "phenoage.panel_complete": "- **{panel}** [9/9] ✅ полная",
    "phenoage.panel_incomplete": "- {panel} [{have}/9] ❌ нет: {missing}",
    "phenoage.cannot_title": "## ❌ PhenoAge по панели {panel}: посчитать нельзя",
    "phenoage.cannot_missing": "Не хватает {n} из 9 маркёров: {missing}.",
    "phenoage.have_in_panel": "Есть в панели: {items}.",
    "phenoage.request_next": "**Дозапросить в следующей панели** (одним забором со всем "
                             "остальным):",
    "phenoage.no_substitution": "Подставлять эти значения из прошлых панелей нельзя — "
                                "результат будет недостоверным (формула чувствительна к "
                                "альбумину и креатинину).",
    "phenoage.title": "## PhenoAge — панель {panel}",
    "phenoage.chrono_age": "- Хронологический возраст: **{value}**",
    "phenoage.value": "- PhenoAge: **{value}**  (Δ {delta} года)",
    "phenoage.mortality": "- Модельный 10-летний риск смертности: **{value}%**",
    "phenoage.source": "Источник — только эта панель: {items}.",
    "phenoage.caveat": "Не диагноз: PhenoAge — популяционная модель по 9 рутинным маркёрам "
                       "(Levine 2018), чувствительна к разовым колебаниям (глюкоза, СРБ, "
                       "креатинин).",
    "phenoage.tracked": "→ записано в profile/biological_age_history.md",

    # ── сверка бланков: причины, методы, баннер самопроверки ──────────
    "reconcile.candidate_hint": "Рядом с каталогом данных лежит похожая на бланки папка: {path}. По догадке она НЕ читается — назовите её один раз: SCHOLION_LABS_DIR='{path}', либо передайте --lab-dir, либо перенесите бланки в raw/lab/.",
    "reconcile.no_folder": "Папка с бланками не найдена: {path}. Укажите --lab-dir PATH или "
                           "задайте SCHOLION_LABS_DIR.",
    "reconcile.autodetect_failed": "(автопоиск не дал результата)",
    "reconcile.no_text_layer": "нет текстового слоя (скан?)",
    "reconcile.empty_file": "пустой/нечитаемый файл",
    "reconcile.marker_absent": "маркер отсутствует в профиле",
    "reconcile.point_absent": "точка на эту дату отсутствует",
    "reconcile.coverage_note": "Провенанс: маркер → месяц → файл-источник и точная дата "
                               "забора. Регенерируется.",
    "reconcile.coverage_not_written": "(не записан: {error})",
    "form.lcms": "ЖХ-МС/МС",
    "form.clia": "ИХЛА",
    "form.elisa": "ИФА",
    "form.icpms": "ИСП-МС",
    "form.biochemistry": "биохимия",
    "form.cbc": "ОАК",
    "form.urine": "моча",
    "selfcheck.failed": "⚠️ Самопроверка анализов не выполнена: {error}",
    "selfcheck.unreadable": "⚠️ Целостность анализов: {n} НЕЧИТАЕМЫХ бланк(ов) — возможна "
                            "потеря данных.",
    "selfcheck.unreadable_hint": "   → откройте эти файлы на Mac (iCloud материализует), затем "
                                 "повторите проверку.",
    "selfcheck.ok": "✅ Целостность анализов: ОК — нечитаемых бланков нет.",
    "skill.install.installed": 'установлено {path} для этой сборки ({version})',
    "skill.install.replaced": 'заменено {path}: было {previous}, стало {version}',
    "skill.install.unchanged": '{path} уже совпадает с этой сборкой ({version}); версия рядом записана',
    "skill.install.failed": 'не удалось записать в {path} — выберите другую папку: `scholion skill --install <папка>`',
    "selfcheck.skill_copy_older": 'копия скилла в {path} установлена из версии {version} и отличается от этой сборки — `scholion skill --install` её заменит',
    "selfcheck.skill_copy_unmarked": 'копия скилла в {path} отличается от этой сборки и не говорит, из какой сборки она взята — `scholion skill --install` заменит её и запишет версию',
    "selfcheck.counters": "   бланков: {files} · совпало точек: {covered} · на ручную "
                          "проверку: {missing} пропуск(ов) / {mismatch} расхожд. (детально: "
                          "scholion reconcile)",

    # ── выгрузка Garmin ───────────────────────────────────────────────
    "wearables.unknown_device": "«{name}» — не тот прибор, который эта сборка умеет читать.",
    "web.life.device.garmin": "Garmin",
    "web.life.device.whoop": "WHOOP",
    "web.life.device.apple_health": "Apple Health",
    "web.life.device.unspecified": "прибор не записан",
    "web.life.device.": "—",
    "web.life.measured_by": "измерено: {device}",
    "web.life.also_answers": "то же измеряет {other}; выше — прибор, который вы назначили",
    "web.life.also_unresolved": "то же измеряет {other}, и отвечающий прибор не назначен — "
                                "это число показано и ни в один вывод не входит",
    "web.life.two_devices_h": "Два прибора мерят одно и то же",
    "web.life.two_devices_body": "{devices} сообщают одно и то же: {metrics}. Это не одно и то же "
                                 "измерение — другое окно, другой алгоритм, другое место на теле, — "
                                 "поэтому ряды не усредняются друг в друга и ни один не идёт в "
                                 "вывод, пока вы не назовёте отвечающий прибор. Показаны оба в "
                                 "любом случае.",
    "web.life.two_devices_settled": "В профиле два прибора ({devices}); где оба мерят одно, "
                                    "отвечает {primary}.",
    "web.life.pick_device": "отвечает {device}",
    "web.life.primary_set": "теперь там, где два прибора мерят одно, отвечает {device}",
    "web.life.wearable_btn": "Перечитать выгрузку носимого",
    "web.life.wearable_note": "Garmin или WHOOP — выгрузка опознаётся по содержимому.",
    "web.life.wearable_done": "{device}: рядов метрик — {metrics}, {range}",
    "web.life.unreadable_files": "Файлы выгрузки, которые не удалось прочитать: {n} — их дни выпали из месячных средних: {files}",
    "web.life.unknown_columns": "Колонки, которые здесь неизвестны и из которых ничего не прочитано: {columns}",
    "wearables.builder_missing": "не найден {path}",
    "wearables.not_an_export": "{path} — не та выгрузка, которую здесь умеют читать. Её открыли и "
                               "посмотрели внутрь: это ни выгрузка Garmin (папка DI_CONNECT), ни "
                               "выгрузка WHOOP (файлы physiological_cycles, sleeps, workouts — "
                               "папкой или тем zip, что приходит письмом).",
    "wearables.wrong_device": "{path} — это выгрузка {found}, а команду просили про {asked}. Не "
                              "прочитано ничего: записать числа одного прибора под именем другого "
                              "— ровно то, ради чего этот слой и сделан. Прочитать как {found}: "
                              "`scholion ingest-wearable '{path}'`.",
    "wearables.no_export": "Выгрузка носимого не найдена. Garmin: свежая копия из Account → Export "
                           "Your Data. WHOOP: More → App Settings → Data Export, приходит ссылкой "
                           "на почту. Положите папку или zip в raw/wearables/ или передайте аргументом.",
    "wearables.candidate_hint": "Рядом с каталогом данных лежит выгрузка {device}: {path}. По "
                                "догадке она НЕ читается — передайте её аргументом, назовите один раз "
                                "(`scholion set-folder {device} '{path}'`) или перенесите в "
                                "raw/wearables/.",
    "wearables.parse_failed": "Выгрузку не удалось разобрать: {error}",
    "wearables.corrections_unreadable": "{path} \u2014 ваши собственные поправки к этим рядам \u2014 не читается ({error}). Ничего не пересобрано: пересборка без них вернула бы точки, которые вы удалили или заменили. Исправьте файл или уберите его в сторону, чтобы пересобрать совсем без поправок.",
    "wearables.nothing_recognised": "{path} открыт как выгрузка {device}, и в нём не нашлось ни "
                                    "одного измерения, которое здесь умеют назвать.",
    "wearables.nightly_note": "Значения по ночам, как их сообщил {device}. Держатся отдельно от "
                              "месячных трендов, потому что отвечают на другой вопрос: что "
                              "изменилось после конкретного вечера.",
    "wearables.done": "{device}: рядов метрик — {metrics}, ночей — {nights}, сохранено прежних "
                      "точек — {preserved}.",
    "wearables.files_unreadable": "⚠ файлы выгрузки, которые НЕ удалось прочитать: {n} — их дни выпали из месячных средних, это не измеренное отсутствие: {files}",
    "wearables.columns_unknown": "Колонки, которые здесь неизвестны и из которых ничего не "
                                 "прочитано: {columns}. Если какая-то из них — нужное измерение, "
                                 "назовите её в profile/wearable_metrics.local.json и перечитайте выгрузку.",
    "wearables.correction_applied": "  ✓ ваша правка применена: {metric} {month} — {action} ({why})",
    "wearables.correction_stale": "  · ваша правка больше ни на что не попадает: {metric} {month} — этого месяца в ряду больше нет",
    "wearables.correction_refused": "  ⚠️ ваша правка НЕ применена: {metric} {month} — {refused}",
    "wearables.shared": "Обе выгрузки сообщают {metrics}. Они хранятся раздельно и НЕ усредняются: "
                        "одинаковое название не делает измерение одинаковым. Назначить, кто "
                        "отвечает: `scholion profile --wearable <прибор>`.",
    "wearables.unspecified": "прибор, которым это записано, не зафиксирован",
    "garmin.builder_missing": "не найден {path}",
    "garmin.candidate_hint": "Рядом с каталогом данных лежит выгрузка носимого: {path}. По догадке она НЕ читается — назовите её один раз: `scholion set-folder garmin '{path}'`, передайте папку аргументом или перенесите в raw/wearables/.",
    "garmin.no_export": "Не найдена папка garmin_export (с DI_CONNECT). Скачайте свежий "
                        "GDPR-экспорт Garmin (Connect → Настройки аккаунта → Экспорт данных), "
                        "распакуйте в garmin_export рядом с проектом — или укажите путь явно.",
    "garmin.parse_failed": "Сбой разбора Garmin: {error}",
    "garmin.nothing_recognised": "В {path} не нашлось распознаваемых данных Garmin.",
    "garmin.nightly_source": "Garmin Connect (GDPR-экспорт), sleepData.json",
    "garmin.nightly_note": "Фазы сна до 2022 года несопоставимы с нынешними: старый прибор "
                           "помечал «глубоким сном» до 81 % ночи. bedtime_min_from_20 — минуты "
                           "от 20:00 местного времени (МСК).",

    # ── полный геном: вызовы, координаты, уровни ClinVar ──────────────
    "genome.confirmed_ref_short": "Референс подтверждён чтением",
    "genome.no_coordinates_for_assembly": "в каталоге нет координаты {assembly} для {rsid}, а файл вызван против {assembly}. Между сборками здесь ничего не пересчитывается: смещение непостоянно даже внутри одной хромосомы, и пересчитанная позиция указала бы на настоящее основание, но не на то. Локус остаётся непрочитанным, пока его координата {assembly} не добавлена из первоисточника.",
    "genome.confirmed_ref": "референс подтверждён вызовом по сайту (0/0), а не выведен из "
                            "отсутствия строки",
    "genome.low_depth_suffix": "; покрытие низкое ({depth} чтений) — вызов ненадёжен",
    "genome.needs_confirmation": "этот вызов стоило бы подтвердить другим методом — {what} ({value})",
    "genome.confirm_low_qual": "низкая оценка качества у самого вызывателя",
    "genome.confirm_allele_fraction_off_half": "риды делятся не пополам, как полагалось бы гетерозиготе",
    "genome.confirm_allele_fraction_low_for_homozygote": "пятая часть ридов и более всё ещё несёт референс",
    "genome.confirm_low_depth": "слишком мало ридов",
    "genome.confirm_filtered": "вызыватель пометил строку фильтром",
    "genome.confirm_imputed": "генотип выведен, а не наблюдён",
    "genome.low_depth": "покрытие низкое ({depth} чтений) — вызов ненадёжен",
    "array.not_on_chip": "этой позиции на чипе {vendor} нет вовсе — её не опрашивали, поэтому по ней ничего не подтверждено и не исключено",
    "array.no_call": "позиция на чипе есть, но вызов не удался — генотипа нет, и это не то же самое, что отсутствие варианта",
    "array.strand_ambiguous": "⚠ у этого локуса ({gene}) аллели {ref}/{alt} — комплементарны сами себе. Если выгрузка сообщила другую цепь, вызов выглядел бы верным и был бы неверным, а массив различить не даёт. Считайте это требующим подтверждения, а не результатом.",
    "array.path_closed": "Этот путь на генотипирующем чипе закрыт. У чипа есть зонд на считанные известные варианты гена и нет глубины вовсе, поэтому «ничего не найдено» означало бы лишь, что отрицательны эти несколько зондов, — а положительный результат чаще был бы неверным, чем верным (BMJ 2021: предсказательная ценность 4,2 % для BRCA1/2 на потребительских чипах; Moscarello 2019: 40 % присланных на подтверждение вариантов ложные). Закрыт, пока нет частотного порога и ярлыка качества входа.",
    "array.open_instead": "На что массив ОТВЕЧАЕТ: каталог локусов — частые фармакогенетические и признаковые варианты, регистр, ради которого чип и сделан. `scholion genome --gene CYP2C19`, `scholion drug <название>`, `scholion array` — покрытие этого чипа по каталогу.",
    "array.coverage_title": "**Этот чип против каталога локусов**",
    "array.coverage_line": "вызвано {called} из {total} локусов каталога ({pct} %) · не вызвалось {no_call} · нет на чипе {absent}",
    "array.absent_header": "Чип их не несёт — по ним ничего не подтверждено и не исключено:",
    "array.ambiguous_header": "Вызваны, но неоднозначны по цепи — считать требующими подтверждения:",
    "array.unreadable": "выгрузка {vendor} лежит здесь, и из неё не прочитано ни одной строки — это отказ чтения файла, а НЕ утверждение о чипе. Пока файл не разобран, ничего не подтверждено и не исключено: проверьте, что файл скачан целиком, и если его открывали и пересохраняли в таблице — возьмите исходную загрузку.",
    "array.no_array": "генотипирующий чип не найден (задайте SCHOLION_ARRAY_FILE или положите выгрузку в папку генома)",
    "array.assembly_declared": "выгрузка сама объявляет сборку в шапке: {assembly} — локусы сопоставляются по rsID, который от неё не зависит",
    "array.called": "вызвано с генотипирующего чипа {vendor}",
    "array.what_it_cannot_do": "Генотипирующий чип читает несколько сотен тысяч выбранных позиций, а не геном. Он не может найти вариант, зонда на который у него нет; его вызовы редких вариантов ненадёжны настолько, что положительный результат требует подтверждения другим методом; и о позициях, которых у него нет, он не говорит ничего. Всё, что сборка сообщает по чипу, несёт этот потолок.",
    "array.summary": "Генотипирующий чип: {vendor}, позиций — {markers}. Это не секвенированный геном — потолок ниже.",
    "genome.assumed_ref_note": "сайта нет в вариантном VCF: это референс ИЛИ отсутствие "
                               "покрытия — там, где есть выравнивание (BAM), их различает "
                               "`scholion recompute`: он читает позиции каталога из него",
    "genome.rsid_unknown": "rsID {rsid} не найден ни в каталоге, ни в Ensembl (или нет сети).",
    "genome.coordinate_only": "Координата найдена, но полная геномная база ещё не подключена "
                              "(нужен genome/*.vcf.gz + .tbi).",
    "genome.need_rsid_or_gene": "нужен rsid или gene",
    "genome.clinvar_not_run": "Ваш VCF ещё не аннотирован по ClinVar. Этот широкий экран "
                              "читает весь файл против всего ClinVar, и такому проходу нужны "
                              "установленные bcftools и htslib — `scholion tools` скажет, есть "
                              "ли они, а шаг описан в `scholion doc preparing-the-genome`. "
                              "Узкому экрану находок, о которых принято сообщать, не нужен "
                              "никто из них: 84 гена ACMG прогоняет `scholion acmg-scan`.",
    "genome.conflict": "Отчёт лаборатории и собственные чтения здесь расходятся: в отчёте "
                       "{reported}, в чтениях {called}. Выше показано то, что говорят чтения — "
                       "у них есть покрытие, их можно перепроверить, и отчёт сделан из них. "
                       "Такое расхождение имеет смысл отнести тому, кто выдал отчёт.",
    "genome.confirmed_by_report": "Собственные чтения и отчёт лаборатории в этой позиции совпадают.",
    "genome.acmg_not_run": "Ваш VCF ещё не сверен со списком ACMG SF. Эту сверку делает "
                           "`scholion acmg-scan`: ей нужен опубликованный файл ClinVar для вашей "
                           "сборки и больше ничего — ни bcftools, ни индекса, — а когда файла "
                           "нет, команда печатает ту единственную загрузку, которая нужна.",
    "genome.apoe_ambiguous": "Обе точки гетерозиготны, и такой генотип — это {a} либо {b}, смотря какой аллель на какой хромосоме; этого файл не несёт. {a} заметно частотнее во всех изученных популяциях — это повод сказать, что вероятнее, а не повод напечатать это как ответ. Разрешается фазировкой или генотипом родителя.",
    "genome.apoe_unexpected": "rs429358 {a} при rs7412 {b} — комбинация, которой ε-гаплотипы не дают; проверьте вызовы, прежде чем что-то из них выводить",
    "genome.indels_not_left_aligned": "⚠ Вставки и делеции в этом списке сопоставлялись БЕЗ левого выравнивания: аннотация шла без референсной FASTA, поэтому индел, записанный иначе, чем копия в ClinVar, был не найден, а не найден и отвергнут. Замен это не касается. Задайте SCHOLION_REFERENCE_FASTA и перезапустите `annotate_clinvar.sh`.",
    "genome.apoe_note": "ε-статус приблизителен без фазировки; для клиники подтвердить.",
    "genome.apoe_unconfirmed": "В паре APOE есть предположенный или неподтверждённый генотип. ε-статус не назначен: сначала подтвердите обе позиции.",
    "genome.indel_not_read": "Подтверждённого чтения длины повтора нет. Нужен индексированный VCF с соответствующей вставкой, опорным основанием и явным генотипом; отсутствие строки или отдельное референсное основание не устанавливает длину повтора.",
    "genome.indel_called": "Длина повтора прочитана из явного генотипа VCF со сверкой опорных аллелей по курируемому окну референса. Это генотип, не клинический вывод.",
    "coverage.why.assembly_mismatch": "Сборки координат выравнивания и ClinVar различаются либо обе сборки не удалось установить. Покрытие не измерено. Подключите согласованные файлы.",
    "genome.refused.host_linear": "У этого хоста жёсткий лимит времени инструмента. Полный проход VCF без готового кэша здесь не начинается: сначала выполните `scholion genome-status` в локальном терминале или постройте индекс, затем повторите запрос. Это не отрицательный генетический результат.",
    "tool.host_ingest_timeout": "Импорт достиг лимита времени этого хоста. Завершённые файлы отмечены в манифесте, незавершённый можно прочитать повторно. Продолжите в локальном терминале: {command}",
    "web.meds.replaced": "Обновлена существующая запись {name}. Сохранённые поля: {kept}.",
    "gene.uncalled_rows": "В {count} строках области нет полного достоверного генотипа выбранного образца. Они не считаются вариантами; число изменений белка не рассчитано.",
    "clinvar.tier.pathogenic": "Патогенные / вероятно патогенные",
    "clinvar.tier.pathogenic.hint": "надо знать: связь с болезнью или носительство",
    "clinvar.tier.drug": "Фармакогенетика",
    "clinvar.tier.drug.hint": "влияет на подбор/дозу лекарств — обсудить с врачом (см. «Лекарства»)",
    "clinvar.tier.risk": "Факторы риска",
    "clinvar.tier.risk.hint": "умеренно повышают риск — контекст для скрининга, не диагноз",
    "clinvar.tier.protective": "Защитные",
    "clinvar.tier.protective.hint": "вариант с защитным эффектом",
    "clinvar.tier.association": "Слабые ассоциации (GWAS)",
    "clinvar.tier.association.hint": "статистическая связь малой силы; не действие",
    "clinvar.tier.uncertain": "Неоднозначные / неопределённые",
    "clinvar.tier.uncertain.hint": "эксперты не сошлись во мнении — как правило, не риск",

    # ── инструментальные исследования и заключения врачей ─────────────
    "studies.reason_several_documents_in_one_file": "в одном файле несколько исследований: {n} — загрузчик пока не умеет их разделять, и ни одно не попало в профиль",
    "studies.reason_part_not_read": "прочитан по частям: взято {kept}, а заключения не отдали столько: {n} — они названы ниже",
    "studies.part_before_the_first_heading": "часть до первого заголовка",
    "studies.reason_no_text": "PDF не отдал текста вовсе — скан без OCR",
    "studies.reason_looks_like_a_lab_form": "лабораторный бланк: числа берёт `ingest-labs`, а не этот загрузчик",
    "studies.reason_conclusion_not_extracted": "читается как исследование, но заключение из него не извлеклось",
    "studies.reason_unreadable": "PDF не удалось прочитать — все доступные читатели на нём упали ({error}); о его содержимом ничего не известно, в следующий запуск он будет прочитан заново",
    "studies.reason_unclassified": "ни заключение, ни лабораторный бланк ни по одному признаку, известному этому загрузчику",
    "studies.kind_default": "исследование",
    "studies.from_conclusion": "из заключения",
    "studies.no_pdf_reader": "Не найден инструмент чтения PDF: pip3 install pdfplumber",
    "studies.folder_not_found": "Папка не найдена: {path}",
    "studies.meta_what": "ЛИЧНЫЕ инструментальные исследования и заключения врачей.",
    "studies.hint": "Поля answers/does_not_answer загрузчик НЕ заполняет — это суждение. "
                    "Пройдите новые записи и допишите, на какие вопросы исследование отвечает, а "
                    "на какие нет.",

    # ── загрузка PDF-бланков анализов ─────────────────────────────────
    "ingest_labs.reason_several_dates": "в документе {n} разных дат забора ({first} … {last}); перед импортом разделите его на бланки одного забора; выбор одной даты исказил бы даты результатов",
    "ingest_labs.reason_ambiguous_date": "на бланке «{raw}» — это либо {first}, либо {second}; на странице не сказано, в каком порядке печатает эта лаборатория, а точка, попавшая не в тот месяц, встаёт в ряд и двигает тренд. Введите дату забора сами через `scholion add-lab` или возьмите выгрузку, где дата записана полностью",
    "ingest_labs.date_from_filename": "дата {date} взята из ИМЕНИ ФАЙЛА, а не с бланка — на самой странице её нет. Файл называет тот, кто его сохранил, и часто по дню скачивания",
    "ingest_labs.reason_no_date": "на бланке не нашлась дата взятия",
    "ingest_labs.reason_no_text": "в файле нет извлекаемого текста (скан без распознавания)",
    "ingest_labs.reason_table_labels": "{n} подписей строк этой таблицы не совпали ни с одним показателем словаря — они перечислены, а не сохранены под приблизительным именем",
    "ingest_labs.reason_no_marker": "дата прочитана, но ни одна строка не совпала с известным показателем",
    "ingest_labs.reason_error": "при чтении этого файла возникло исключение {type}: {text} — остальная папка обработана; этот файл нет, и он будет прочитан заново при следующем запуске",
    "fhir.title": "**Бандл FHIR:** {path} — наблюдений {observations}",
    "fhir.dry_run": "взял бы {results} (ничего не записано)",
    "fhir.added": "внесено в профиль: {n}",
    "fhir.refused": "{label} — не записано: {reason}",
    "fhir.not_taken": "**Не взято, по причинам:**",
    "labs.date_source_issued": "· дата выпуска отчёта; дата забора не записана",
    "fhir.reason.invalid_quantity": "значение не является конечным числом",
    "fhir.reason.ambiguous_loinc": "указанные коды относятся к разным измерениям; ряд не выбран",
    "fhir.reason.invalid_date": "некорректная дата измерения",
    "fhir.reason.reference_unit_mismatch": "единица референсного интервала отличается от единицы результата",
    "fhir.reason.external_score_not_supported": "внешняя оценка с неподдержанной шкалой или методикой; она не принята за расчёт Scholion",
    "fhir.reason.no_quantity": "в ресурсе нет числового значения (кодированный результат, панель-группировка, вложение)",
    "fhir.reason.metric_unit_not_ours": "измерение тела в единице, которой эта метрика не держит — здесь ничего не пересчитывается, а вес в фунтах, попавший в ряд в килограммах, и есть та самая тишина, ради которой этот шлюз написан",
    "fhir.metrics_taken": "измерений тела записано в слой метрик: {n}",
    "fhir.metrics_dry": "взял бы в слой метрик измерений тела: {n} (ничего не записано)",
    "fhir.reason.loinc_is_a_body_metric": "Измерение тела, а не лабораторный аналит. Соответствующая метрика тела указана рядом с кодом, если она доступна.",
    "fhir.reason.loinc_not_in_catalogue": "кода LOINC нет в словаре этой сборки — сопоставить по названию значило бы угадать, что это за показатель",
    "fhir.reason.no_loinc": "у наблюдения нет кода LOINC вовсе",
    "fhir.reason.no_date": "нет даты; результат без даты в ряду не место",
    "fhir.reason.not_final": "источник сам не считает результат окончательным (статус не final/amended/corrected)",
    "fhir.profile_facts": "бандл сообщает о своём пациенте ещё и {facts}. НЕ применено: файл может содержать родственника, образец или двух человек, а взять личность из файла — та ошибка, которая потом отравляет всё остальное. Если это вы — задайте сами: `scholion init --sex … --birth-year …`",
    "fhir.unreadable": "{path} не читается как JSON: {error}",
    "fhir.not_a_bundle": "это ресурс FHIR типа «{kind}», а не Bundle. Выгрузите бандл целиком — одиночный ресурс истории не несёт",
    "ingest_labs.folder_empty": "в {path} нет ни одного файла с результатами — ни PDF, ни выгрузки CSV/TSV/TXT",
    "ingest_labs.source_outside_folder": "Ссылка на файл ведёт за пределы выбранной папки анализов. Для импорта выберите папку, где находится сам файл.",
    "ingest_labs.no_pdf_reader": "Не найден инструмент чтения PDF. Установите в Терминале: pip3 "
                                 "install pdfplumber",
    "ingest_labs.folder_not_found": "Папка не найдена: {path}",

    # ── сетевой доступ из этого Python ────────────────────────────────
    "net.offline": "SCHOLION_OFFLINE=1 — сетевые запросы отключены",
    "server.remote_bind_refused": "отказ от привязки к {host}: разрешён только loopback, иначе профиль был бы открыт в сеть. Задайте SCHOLION_ALLOW_REMOTE=1, чтобы осознанно переопределить.",
    "prs.offline": "SCHOLION_OFFLINE=1 — сервер полигенных оценок не запускается (uvx тянул бы его с PyPI)",
    "sources.kind.mirror": "Везётся в сборке и обновляется наверху — {n}",
    "sources.kind.pipeline": "Скачивается геномным конвейером — {n}",
    "sources.kind.live": "Спрашивается в момент запроса, ничего не хранится — {n}",
    "sources.license_line": "лицензия: {license}",
    "sources.line_bundled_stamped": "копия, приехавшая с пакетом ({date})",
    "sources.manual.reference": "референсный геном и его аннотация — десятки гигабайт; геномный конвейер тянет их один раз",
    "sources.manual.live": "ничего не хранится, поэтому нечего импортировать: адрес спрашивается, только когда препарата или локуса нет в локальной базе, и отправляется только это название",
    "sources.title": "**Справочные источники** — что зеркалит эта сборка и когда обновлялось",
    "sources.how_to_read": "Источнику, который обновляется наверху, нужен путь импорта, иначе зеркало расходится с тем, чем себя называет. `scholion sources --refresh` подтягивает то, что автоматизируется; остальные честно называют, что нужно сделать руками и почему.",
    "sources.auto_header": "Импортируются автоматически — {n}",
    "sources.manual_header": "Вручную — {n}",
    "sources.line_local": "обновлено на этой машине ({date})",
    "sources.line_bundled_newer": 'ваше обновление ({local}) старше копии, которую несёт эта сборка ({bundled}), поэтому отвечает комплектная копия',
    "sources.line_local_undated": 'локальная копия без даты — отвечает она, и сравнить её с комплектной нельзя',
    "sources.line_bundled": "копия, приехавшая с пакетом",
    "sources.cadence": "меняется наверху: {text}",
    "sources.offline": "SCHOLION_OFFLINE=1 — импорту нужна сеть, поэтому он не запускается",
    "sources.fetch_failed": "не удалось прочитать {url}",
    "sources.refreshed": "{source}: проверено определений аллелей — {n}, изменено — {changed}",
    "sources.no_changes": "{source}: проверено, расхождений нет",
    "sources.manual.generic": "этот источник нельзя импортировать автоматически",
    "sources.manual.mane": "Не импортируется автоматически, потому что меняет не значение в базе, а ФОРМУ измерения: каллабилити сейчас считается по локусу гена с полем 10 кб, а MANE Select переносит её на кодирующую последовательность одного согласованного транскрипта плюс сайты сплайсинга. Это изменение конвейера со своими референсными файлами, и оно должно быть осознанным шагом со сравнением старых и новых чисел рядом — а не фоновым обновлением, которое молча меняет смысл процента.",
    "sources.manual.clinvar": "ClinVar аннотируется против вашего собственного генома — нужен bcftools и геномный конвейер, а не скачивание каталога",
    "sources.manual.pgs": "модель PGS закрепляется намеренно: принятие новой рвёт ряд, поэтому это решение, а не обновление",
    "sources.manual.eflm": "это заменило бы плоскую зону «у границы» в 10 % на reference change value по каждому аналиту — нужны коэффициенты внутрииндивидуальной биологической вариации, а они берутся из этой базы, а не из чьей-либо памяти. Между «здесь» и «там» стоят регистрация и сверка по каждому показателю.",
    "sources.manual.loinc": "LOINC требует регистрации и принятия условий, а сопоставление кода с показателем нуждается в медицинской проверке",
    "sources.manual.acmg": "список вторичных находок ACMG публикуется статьёй; человек читает её и фиксирует версию",
    "sources.manual.longevitymap": "лицензия запрещает бандлить, поэтому скрипт сборки тянет его в вашу копию",
    "sources.init_hint": "Справочные источники: `scholion sources` показывает, что зеркалит сборка; `scholion sources --refresh` подтягивает то, что импортируется автоматически (сегодня — CPIC). Без этой команды ничего не скачивается.",
    "net.diag_target_unknown": "«{value}» — не та проверка, которую здесь знают. Проверка связи выбирает адрес из закреплённого списка, а не принимает его снаружи: этот маршрут доступен любой странице в браузере. Известные проверки: {accepted}.",
    "net.diag_host_refused": "проверка связи обращается только к справочным хостам, которые использует сам инструмент, и только по https — произвольный адрес не запрашивается",
    "net.offline_deliberate": "SCHOLION_OFFLINE=1 — сетевые запросы отключены сознательно",
    "net.offline_hint": "снимите переменную окружения SCHOLION_OFFLINE, если сеть нужна",
    "net.certificates_hint": "Похоже на отсутствие корневых сертификатов у Python на Mac. Один "
                             "раз выполните в Терминале: /Applications/Python\\ 3.13/Install\\ "
                             "Certificates.command (или: pip3 install --upgrade certifi).",
    "net.tls_verify_failed": "Проверка сертификата не прошла — запрос отменён. Ответ по "
                             "непроверенному каналу может быть подменён, а из него берётся класс "
                             "препарата и пара ген↔препарат. Обойти проверку осознанно: "
                             "SCHOLION_TLS_INSECURE=1.",
    "net.tls_insecure_warning": "⚠ SCHOLION_TLS_INSECURE=1 — сертификат НЕ проверяется, "
                                "ответ может быть подменён.",

    # ── расчёт полигенных баллов по PGS Catalog ───────────────────────
    "prs.no_uvx": "не найден uvx — установите uv (https://docs.astral.sh/uv)",
    "prs.server_silent": "сервер just-prs завершился без ответа",
    "prs.server_silent_why": "сервер just-prs завершился без ответа (код выхода {code}). Что он сказал — напечатано выше этой строки. Одна известная причина: зависимость сайдкара разрешилась в версию, под которую он не писался, — этот запуск ограничивает разрешение «{constraint}» через UV_CONSTRAINT; если строки выше называют fastmcp или расширение задач, ограничение не применилось",
    "prs.search_empty": "search_scores: пустой ответ",
    "prs.no_coverable_models": "нет покрываемых моделей (все genome-wide или без метаданных)",
    "prs.fallback_chosen": "    fallback search_scores → {pgs_id} ({variants} вариантов), "
                           "match_rate={rate}",
    "prs.no_traits": "нет признаков (пуст prs_traits.json или фильтр --only ничего не нашёл)",
    "prs.vcf_not_found": "VCF не найден: {path}",
    "prs.normalising": "→ нормализую геном в генотипы (полный VCF — это долго, ~минуты; "
                       "результат кэшируется)…",
    "prs.scoring_progress": "→ Расчёт PGS выполняется…",
    "prs.normalised": "  ✓ нормализовано: {path}",
    "prs.normalise_failed": "  ⚠ нормализация не удалась ({error}) — считаю по сырому VCF "
                            "(медленнее)",
    "prs.args_rejected": "    ⚠ сервер не принял {args} — повтор без них",

    # ── чтение tabix-индекса ──────────────────────────────────────────
    "genome.bad_tabix": "{path}: не похоже на tabix-индекс",

    # ── the language switcher: every language is named in itself ─────────
    "web.lang.en": "English",
    "web.lang.ru": "Русский",

    # ── web: the page frame ──────────────────────────────────────────────
    "web.header.subtitle": "геном · анализы · назначения",
    "web.header.local_badge": "работает локально · ассистент опционален",
    "web.header.local_badge_hint": "Почему это важно и как подключить модель — «Ассистент» в меню ☰",
    "web.header.disclaimer": "Не диагноз и не назначение. Материал для обсуждения с лечащим "
                             "врачом. Ассистент не меняет терапию.",
    "web.header.build": "сборка {version}",
    "web.header.language": "Язык интерфейса",

    # ── web: the tabs ────────────────────────────────────────────────────
    "web.tab.overview": "Обзор",
    "web.tab.labs": "Анализы",
    "web.tab.genome": "Геном",
    "web.tab.lifestyle": "Образ жизни",
    "web.tab.second_opinion": 'Радар',
    "web.tab.assistant": "Ассистент",

    # ── web: words shared by every screen ────────────────────────────────
    "web.common.loading": "загрузка…",
    "web.common.loading_parts": "загрузка… получено: {done}",
    "web.common.error": "ошибка",
    "web.common.error_prefix": "Ошибка: ",
    "web.common.failed": "не удалось",
    "web.common.failed_prefix": "Не удалось: ",
    "web.common.canceled": "Отменено",
    "web.common.folder_chosen": "Папка выбрана ✓",
    "web.common.folder_reset": "Папка сброшена",
    "web.common.opening_picker": "Открываю выбор папки…",
    "web.common.added": "Добавлено ✓",
    "web.common.saved": "Записано ✓",

    # ── web: the source chips ────────────────────────────────────────────
    "web.source.release": "версия {release}",
    "web.source.updated": "обновлено {date}",
    "web.source.synced": "синхр. {date}",
    "web.source.absent": "нет данных",
    "web.source.pick_btn": "папка",
    "web.source.pick_title": "Выбрать папку с данными на диске",
    "web.source.reset_title": "Вернуть папку по умолчанию (профиль)",
    "web.source.local_label": "Локальный профиль",
    "web.source.local_kinds": "анализы, назначения, показатели, геном",
    "web.source.profile_updated": "обновлён {date}",
    "web.source.public_label": "Международные базы",

    # ── web: the status vocabulary of the badges ─────────────────────────
    "web.flag.high": "выше нормы",
    "web.flag.low": "ниже нормы",
    "web.flag.ok": "норма",
    "web.flag.near": "у границы",
    "web.flag.unknown": "нет данных",
    "web.flag.unconfirmed": "правило не подтверждено",
    "web.flag.unassessed": "не оценено",
    "web.level.high": "важно",
    "web.level.moderate": "внимание",
    "web.level.low": "ок",
    "web.level.unknown": "нет данных",
    "web.severity.high": "высокий риск",
    "web.severity.moderate": "внимание",
    "web.severity.low": "низкий",
    "web.severity.unassessed": "интерпретация не дана",
    "interactions.scope_unheld": "Совпадение классов препаратов не подтверждает заявленное в строке взаимодействие конкретных лекарств. Клиническая оценка взаимодействия для этих входных данных не дана.",
    "interactions.management_withheld": "Тактика не сформулирована: {reason}",
    "web.near.margin": "{pct}% до {side} границы {bound}",
    "web.near.corridor": "{pct}% ширины коридора",
    "web.decision.crossed": "порог действия пройден: {label} ({sign} {value})",
    "web.decision.not_reached": "порог действия {value} ({label}) — не достигнут",

    # ── web: the goal dashboard ──────────────────────────────────────────
    "web.goal.not_set": "Цель ещё не задана. Заполненный образец — в "
                        "profile/health_goals.json под `_meta._example`.",
    "web.goal.title": "Ваша цель по показателям",
    "web.goal.as_of": "данные на {date}",
    "web.goal.in_one_phrase": "Одной фразой:",
    "web.goal.targets_h": "Целевые показатели",
    "web.goal.col_marker": "Показатель",
    "web.goal.col_now": "Сейчас",
    "web.goal.col_best": "Ваш лучший (год)",
    "web.goal.col_target": "Цель",
    "web.goal.lg_now": "сейчас",
    "web.goal.lg_series": "ваши измерения",
    "web.goal.lg_best": "лучшее историческое",
    "web.goal.lg_target": "цель",
    "web.goal.lg_window": "ваше опорное окно",
    "web.goal.body_h": "Вес и состав тела",
    "web.goal.weight": "Вес",
    "web.goal.bodycomp": "Состав тела",
    "web.goal.metabolism_h": "Метаболизм и гормоны",
    "web.goal.fitness_h": "Аэробная форма и печень",
    "web.goal.aerobic": "Аэробная форма",
    "web.goal.ldl_alt": "ЛПНП/АЛТ",
    "web.goal.ds_fat": "Жир %",
    "web.goal.ds_muscle": "Мышцы",
    "web.goal.note": "Данные живые — из той же модели, что читает всё остальное приложение "
                     "(анализы + трекер + весы). После новой панели анализов или взвешивания точки "
                     "появляются сами; сверяйте их с жёлтыми целевыми линиями и зелёным опорным "
                     "окном — и то и другое берётся из цели, которую вы задали. "
                     "Там, где цель — состав тела, ключевая метрика {key_metric}, а не только "
                     "цифра на весах.",
    "web.goal.note_key": "жир вниз при мышце на месте",
    "web.goal.chart_nodata": "Рядов здесь пока нет — график появится, когда будет что "
                             "рисовать.",
    "web.goal.charts_unavailable": "Графики недоступны (не загрузился chart.min.js). Перезапустите "
                                   "приложение и обновите страницу.",

    # ── web: overview ────────────────────────────────────────────────────
    "web.header.subject": "субъект {subject}",
    "web.header.genome_gaps": "{n} целевых генов не прочитано из генома",
    "web.header.demo_banner": "ДЕМО — вымышленный человек. Ничто на этих экранах не относится "
                              "к вам: числа, назначения и генотипы сгенерированы. Свой профиль "
                              "заводится командой «scholion init».",
    "count.prescriptions.one": "{n} назначение",
    "count.prescriptions.few": "{n} назначения",
    "count.prescriptions.many": "{n} назначений",
    "web.doc.list_title": "Документы этой сборки",
    "web.doc.back": "назад в приложение",
    "web.doc.foot": "Документ, который едет внутри пакета. Тот же текст печатает "
                    "`scholion doc <имя>` в командной строке.",
    "web.second.for_clinician": "Страница для врача",
    "web.second.for_clinician_note": "что это за программа, на одну страницу — откроется в "
                                     "новой вкладке, печатается на один лист",
    "web.overview.person_h": "Человек",
    "web.overview.metrics_h": "Мои показатели",
    "web.overview.focus_h": "Фокус внимания",
    "web.overview.watched_h": "Показатели под контролем",
    "web.overview.stat_above": "из них выше потолка",
    "web.overview.stat_below": "из них ниже пола",
    "web.overview.stat_abnormal": "вне нормы из измеренных маркёров",
    "web.overview.stat_suggested": "кандидатов анализов",
    "web.overview.red_h": "Вне нормы сейчас",
    "web.overview.red_window": "за последние 12 месяцев",
    "web.overview.stale_hidden": "Ещё {count} старше 12 мес. скрыто — смотрите на вкладке «Анализы».",
    "web.overview.tests_h": "Предложения анализов",
    "web.overview.no_red": "Отклонений нет. Измерено показателей: {n}.",
    "web.overview.no_red_nodata": "Ничего ещё не измерено, поэтому и отмечать нечего. "
                                  "Загрузите анализы — и эта строка начнёт что-то значить.",
    "web.overview.no_priority_tests": "\u041f\u043e \u0434\u043e\u0441\u0442\u0443\u043f\u043d\u044b\u043c \u0434\u0430\u043d\u043d\u044b\u043c \u043e\u0431\u043e\u0441\u043d\u043e\u0432\u0430\u043d\u043d\u044b\u0445 \u043f\u0440\u0435\u0434\u043b\u043e\u0436\u0435\u043d\u0438\u0439 \u0430\u043d\u0430\u043b\u0438\u0437\u043e\u0432 \u043d\u0435\u0442.",

    # ── web: focus of attention ──────────────────────────────────────────
    "web.focus.track_tip": "база {base} · сейчас {now} · ориентир {target}",
    "web.focus.baseline": "база {value}",
    "web.focus.target": "ориентир {value} {unit}",
    "web.focus.since": "с {date}",
    "web.focus.vs_baseline": "{delta} к базе",
    "web.focus.mean_over": "среднее за {nights} {from} → {to}",
    "web.focus.levers_h": "Рычаги — что показывают собственные данные",
    "web.focus.expected_prefix": "ожидаемо ",
    "web.focus.now": "сейчас: {text}",
    "web.focus.journal_h": "Журнал эпизодов",
    "web.focus.journal_count": "· {entries}",
    "web.focus.journal_empty": "· пока пуст",
    "web.focus.alcohol_none": "алкоголя не было",
    "web.focus.alcohol_light": "1–2 порции",
    "web.focus.alcohol_heavy": "больше",
    "web.focus.late_meal": "поздний плотный ужин",
    "web.focus.note_placeholder": "заметка",
    "web.focus.save": "Записать",
    "web.focus.questions_h": "Вопросы, которые из этого следуют",
    "web.focus.entry_removed": "Запись удалена ✓",
    "web.focus.entry_saved": "Записано ✓ · всего {n}",
    "web.focus.save_failed": "Не удалось записать",

    # ── web: labs ────────────────────────────────────────────────────────
    "web.labs.within_h": "В пределах нормы ({n})",
    "web.labs.other_h": "Другие записанные результаты ({n})",
    "web.labs.none_out_unassessed": "Среди оценённых результатов нет флага выхода за референс. Часть результатов не оценена; это не заключение «всё в норме».",
    "web.labs.title": "Анализы: {abnormal} отклонений из {total}",
    "web.labs.pick_docs": "Папка исследований (PDF)",
    "web.labs.reingest": "Обновить из папки",
    "web.labs.add_manually": "Добавить вручную",
    "web.labs.docs_folder_set": "Папка исследований: {path}. По кнопке «Обновить» приложение "
                                "разбирает PDF и само пересобирает сводку анализов — labs.json "
                                "создаётся автоматически, выбирать его не нужно.",
    "web.labs.docs_folder_unset": "Укажите ОДНУ папку с исходными PDF (напр. «Лабораторные "
                                  "исследования»). Приложение само извлечёт показатели с датами и "
                                  "создаст сводку анализов — отдельный labs.json выбирать не "
                                  "нужно.",
    "web.labs.reading_pdf": "Читаю PDF из папки…",
    "web.labs.ingest_files": "Обработано файлов: {n}",
    "web.labs.ingest_points": ", добавлено точек: {points}, пропущено (без изменений/не анализы): "
                              "{skipped}.",
    "web.labs.ingest_nothing_new": "Новых показателей не найдено (возможно, всё уже загружено).",
    "web.labs.points_added": "добавлено точек: {n} ✓",
    "web.labs.no_new_data": "Новых данных нет",
    "web.labs.add_note": "Новая точка добавится в историю анализов. Инструменты и тренды обновятся сразу.",
    "web.labs.genome_link": "геном: {text}",
    "web.labs.owner_note": "заметка владельца",

    # ── web: the add forms ───────────────────────────────────────────────
    "web.form.marker": "Показатель",
    "web.form.new_option": "— новый —",
    "web.form.date_month": "Дата (YYYY-MM)",
    "web.form.date_day": "Дата (YYYY-MM-DD)",
    "web.form.value": "Значение",
    "web.form.save": "Сохранить",
    "web.form.key": "Ключ",
    "web.form.name": "Название",
    "web.form.name_placeholder": "Мой показатель",
    "web.form.unit": "Ед.",
    "web.form.ref_from": "Норма от",
    "web.form.ref_to": "Норма до",
    "web.form.fill_required": "Заполните показатель, дату и значение",

    # ── web: the drug check ──────────────────────────────────────────────
    "web.drug.title": "Проверить препарат",
    "web.drug.intro": "«Полная проверка» = фармакогенетика + взаимодействия с вашими текущими "
                      "назначениями + мониторинг. Готовит второе мнение к разговору с врачом.",
    "web.drug.placeholder": "название препарата, напр. метформин или аспирин",
    "web.drug.full_check": "Полная проверка",
    "web.drug.pgx_only": "Только фармакогенетика",
    "web.drug.names_note": "Русские названия ищутся автоматически: локальная база → "
                           "международная RxNorm (перевод/действующее вещество). В сеть ходит "
                           "только второй шаг, и уходит из него ровно одно — набранное название "
                           "препарата; ни профиль, ни анализы, ни геном. Без связи отвечает одна "
                           "локальная база.",
    "web.drug.checking_full": "проверяю (в т.ч. в международной базе)…",
    "web.drug.checking": "проверяю…",
    "web.drug.found_online": "найдено онлайн",
    "web.drug.gene": "ген",
    "web.drug.resolved_online": "определён онлайн",
    "web.drug.phenotype_label": "Фенотип пациента:",
    "web.drug.discuss": "Что обсудить с врачом:",
    "web.drug.rxnorm_source": "источник: RxNorm/RxClass (международная база NLM)",
    "web.diag.no_internet": "Нет доступа в интернет из приложения",
    "web.diag.online_search_off": "Онлайн-поиск препаратов и генов сейчас недоступен:",

    # ── web: dose and critical context ───────────────────────────────────
    "web.dose.title": "Дозовый и критический контекст",
    "web.dose.subtitle": "цифры и ссылки, а не «по направлению»",
    "web.dose.doses": "Дозы: нутрицевтическая {nutritional} · фармакологическая {pharmacologic}",
    "web.dose.effect": "эффект: {text}",
    "web.dose.by_dose": "по дозе: {text}",
    "web.dose.your_numbers": "ваши цифры:",
    "web.dose.not_measured": "не сдавали",
    "web.dose.forms": "Формы: {text}",
    "web.dose.alternatives_h": "Что обсуждают как альтернативу",
    "web.dose.melatonin": "мелатонин/сон: {text}",
    "web.dose.metabolic": "метаболика: {text}",
    "web.dose.caveat": "оговорка: {text}",

    # ── web: the second opinion on one prescription ──────────────────────
    "web.rx.title": "Второе мнение: {drug}",
    "web.rx.overall": "итог: {level}",
    "web.rx.class": "класс: {name}",
    "web.rx.not_identified": "не распознан в базах",
    "web.rx.local_db": "локальная база",
    "web.rx.pgx_unchecked": "Фармакогенетика по CPIC НЕ проверялась — {why}. Это не то же самое, "
                            "что «её у препарата нет».",
    "web.rx.labs_no_rule": "Правила лабораторного контроля для этого класса ({classes}) в каталоге "
                           "нет — это не то же самое, что «контроль не нужен».",
    "web.rx.labs_class_unknown": "Класс препарата не определён, поэтому про лабораторный контроль "
                                 "сказать нечего.",
    "web.rx.no_pgx": "В справочнике CPIC от {date} не найдены рекомендации по дозе или эффекту этого препарата на основании генов.",
    "web.rx.curated_value": "куратор",
    "web.rx.actionable": "важен",
    "web.rx.your_phenotype": "ваш фенотип:",
    "web.rx.your_variants": "ваши варианты:",
    "web.rx.no_lab_control": "Специфического лабораторного контроля по классу не требуется.",
    "web.rx.not_taken_yet": "не записано в этом профиле",
    "web.rx.monitor_while": "Контролировать при приёме: {text}",
    "web.rx.near_note": "В норме, но у границы коридора: {names} — при этом препарате следить "
                        "особенно.",
    "web.rx.watch_note": "У вас уже отклонены: {names} — это важно учесть при этом препарате.",
    "web.rx.with_yours": "с вашими:",
    "web.rx.mechanism": "механизм: {text}",
    "web.rx.what_to_do": "что делать: {text}",
    "web.rx.no_interactions_partial": "Явных взаимодействий с опознанной частью вашего текущего "
                                      "списка не найдено. НЕ сравнивалось, потому что класс не "
                                      "определён: {names}.",
    "web.rx.no_interactions": "Явных взаимодействий с вашими текущими назначениями не найдено.",
    "web.rx.via_gene": "ген {gene}",
    "web.rx.via_drug_name": "по названию препарата",
    "web.rx.genotype": "генотип {genotype}",
    "web.rx.clinvar_h": "ClinVar по препарату",
    "web.rx.clinvar_note": "ваши варианты из свежей ClinVar, связанные с этим лекарством",
    "web.rx.h_genome": "Ваш геном",
    "web.rx.h_labs": "Ваши анализы",
    "web.rx.h_meds": "Ваши назначения",

    # ── web: what to test ────────────────────────────────────────────────
    "web.tests.title": "Предложения анализов ({n})",
    "web.tests.done": "сдано",
    "web.tests.done_why": "уже измерено ({date}) — плановый контроль, не дозаказ; повтор "
                          "ориентировочно через ~{months} мес.",
    "web.tests.specialist": "к кому: {name}",
    "web.tests.why": "зачем: {text}",
    "web.tests.none_pending": "Из того, что есть в профиле, новых назначений сейчас не "
                              "выходит. Это утверждение о правилах и об этих данных — "
                              "не о том, что вы сдавали или не сдавали.",
    "web.tests.routine_h": "Плановый контроль — уже сдано, следим по интервалу",

    # ── web: the health radar and the second look ────────────────────────
    "web.delta.unchanged": "без изменений",
    "web.delta.better": "лучше на {n}",
    "web.delta.worse": "хуже на {n}",
    "web.body.title": "Системы тела",
    "web.body.figure_h": "Фигура",
    "web.body.radar_h": "Радар",
    "web.body.hint": "Свечение — оценка системы, кольцо вокруг органа — какая доля её "
                     "маркеров измерена. Выберите систему на любой из картинок.",
    "web.body.of": "{measured} из {total}",
    "web.body.picked": "{label}: {score}/100, измерено {measured} из {total}. {where}",
    "web.body.where_organ": "Показывается на теле.",
    "web.body.where_blood": "Места на теле нет — измеряется в крови.",
    "web.body.where_whole": "Места на теле нет — относится ко всему телу.",
    "web.body.no_sex": "Пол в профиле не указан. Фигура бывает мужская или женская, "
                       "третьей нет, а угадывать нельзя: радар справа от пола не зависит.",
    "web.body.credit": "Силуэт: Servier Medical Art, CC BY 4.0",
    "web.body.place.pituitary": "гипофиз",
    "web.body.place.thyroid": "щитовидная железа",
    "web.body.place.heart": "сердце",
    "web.body.place.adrenals": "надпочечники",
    "web.body.place.liver": "печень",
    "web.body.place.pancreas": "поджелудочная железа",
    "web.body.place.kidneys": "почки",
    "web.body.place.gonads": "половые железы",
    "web.body.where_organs": "Показывается на теле: {places}.",
    "web.body.tip_part": "{dom} · {label}: {score}/100, измерено {measured} из {total}.\n"
                         "Вырабатывается: {place}.",
    "web.radar.not_enough": "Недостаточно данных для диаграммы (нужно ≥3 системы с анализами). "
                            "Загрузите анализы из папки на вкладке «Анализы».",
    "web.radar.tip": "{label}: {score}/100 ({ok}/{total} в норме)",
    "web.radar.tip_partial": "{label}: {score}/100 (в норме {ok} из {measured} измеренных; "
                             "в домене заявлено {total})",
    "web.radar.was": "было {score}/100 по {compared} показателям, у которых есть более "
                     "ранняя точка ({date}) — {word}",
    "web.radar.prev_measurement": "пред. измерение",
    "web.radar.no_previous": "нет предыдущего измерения для сравнения",
    "web.radar.now": "сейчас",
    "web.radar.previous": "прошлое измерение",
    "web.second.title": 'Радар — каждая система организма перед визитом к врачу',
    "web.second.print": "Печать / PDF",
    "web.second.overall": "Общий индекс здоровья:",
    "web.second.was": "было {score} ({date})",
    "web.second.stale_lead": "давние (не переизмерялись ≥1,5 года) — не текущий статус:",
    "web.second.vs_prev": "к прошлому измерению ({date}: {score}/100)",
    "web.second.no_current": "актуальных отклонений нет",
    "web.second.factors_h": "Важные факторы — что обсудить с врачом",
    "web.second.no_domain_issues": "Явных отклонений среди {n} систем, по которым хватило "
                                   "данных, нет.",
    "web.second.no_domain_data": "Ни по одной системе пока не хватает измерений для суждения. "
                                 "Радар показывает форму; вердикты ждут данных.",
    "web.second.print_title": "Scholion — материал к разговору, подготовлен дома",
    "web.second.print_name": "ФИО",
    "web.second.print_dob": "Дата рождения",
    "web.second.print_date": "Дата",
    "web.second.print_foot": "Этот лист сформирован на личном компьютере пациента из файлов, "
                             "которые ведёт сам пациент. Это не бланк лаборатории, номера "
                             "исследования у него нет: любое значение отсюда стоит сверить с "
                             "оригиналом, прежде чем на него опираться. Это не диагноз и не "
                             "назначение; лист ни о чём не просит, кроме как рассмотреть "
                             "заданные в нём вопросы.",
    "web.second.pgx_h": "Фармакогенетика — на будущее",
    "web.second.no_drug_flags": "Ни один из {n} препаратов списка наблюдения, для которых нашёлся "
                                "генотип, флага не дал.",
    "web.second.pgx_basis": "По имеющимся генотипам можно судить о {k} из {n}. Остальные "
                            "печатают общее правило для препарата — не утверждение о вас.",
    "web.second.pgx_basis_none": "Ни об одном из {n} по имеющимся генотипам судить нельзя: ниже "
                                 "общее правило для каждого препарата, а не утверждение о вас.",
    "web.second.no_drug_data": "Ни один из {n} препаратов списка наблюдения оценить не по чему — "
                               "генотипов для нужных генов в профиле нет. Это утверждение о "
                               "данных, а не о препаратах.",
    "web.second.tests_h": "\u0410\u043d\u0430\u043b\u0438\u0437\u044b \u0434\u043b\u044f \u043e\u0431\u0441\u0443\u0436\u0434\u0435\u043d\u0438\u044f",
    "web.panels.genetic": "\u0413\u0435\u043d\u0435\u0442\u0438\u0447\u0435\u0441\u043a\u0430\u044f \u043f\u0430\u043d\u0435\u043b\u044c",
    "web.tests.none_supported": "\u041f\u043e \u0434\u043e\u0441\u0442\u0443\u043f\u043d\u044b\u043c \u0434\u0430\u043d\u043d\u044b\u043c \u043e\u0431\u043e\u0441\u043d\u043e\u0432\u0430\u043d\u043d\u044b\u0445 \u043f\u0440\u0435\u0434\u043b\u043e\u0436\u0435\u043d\u0438\u0439 \u0430\u043d\u0430\u043b\u0438\u0437\u043e\u0432 \u043d\u0435\u0442.",
    "web.second.by_system_h": "По системам организма — что вне коридора, что на систему действует, что спросить",
    "web.second.genetics_lead": 'В каждом блоке есть и генетическая половина системы: список генов из выгрузки Gene Curation Coalition (кто заявил связь, с какой силой, при каком наследовании), и сколько из него прочитано в этом геноме — никогда внутри индекса 0–100 и вердикта. Полигенные баллы остаются на вкладке «Геном». Если геном не полный, блок говорит, что добавил бы полный.',
    "web.second.systems_silent": "ничего открытого по: {systems}",
    "web.second.tests_all_placed": "каждое ожидающее предложение стоит в блоке своей системы выше",
    "web.second.routine_elsewhere": "Ещё {n} — плановый контроль: уже сдано, следим по интервалу. "
                                    "Они на вкладке",

    # ── предложение цели ─────────────────────────────────────────────────
    "goalgen.why.guideline": "{body} публикует этот ориентир ({year}).",
    "goalgen.why.guideline_conditional": "{body} публикует этот ориентир ({year}) для людей "
                                         "с состоянием «{condition}». Относится ли это к "
                                         "вам — по профилю не подтвердить.",
    "goalgen.why.no_target": "{body} рассмотрело этот маркёр и отказалось задавать целевое "
                             "значение. Это и есть вывод, а не пробел — числа здесь не "
                             "предлагается.",
    "goalgen.why.personal_best": "Наблюдавшееся историческое значение — {date}, из {readings} за {months} мес. Экстремум записанного ряда не является оптимумом здоровья или лечебной целью.",
    "goalgen.why.reference": "Стенка лабораторного коридора. Слабее двух других: «внутри "
                             "нормы» — это то, где большинство и так находится, а не цель.",
    "goalgen.how_to_read": "Предложение клинической цели требует самостоятельного основания и известной применимости. Измеренные значения и референсные границы остаются наблюдениями, а не автоматическими лечебными целями. Ранее записанные вами или врачом цели сохраняются.",
    "goalgen.basis": "Основание цели: {detail}",
    "goalgen.observation_only": "Только наблюдение; это число не предложено как лечебная цель.",
    "goalgen.observed_value": "Записанное значение для сравнения: {value} {unit}; дата наблюдения: {date}.",
    "goalgen.skip.censored": "последний результат — граница, а не точное значение; сравнение с целью не поддержано",
    "goalgen.skip.target_basis": "клиническая цель или её применимость не имеют самостоятельного основания",
    "goalgen.skip.observation_only": "наблюдения доступны, но не обосновывают клиническую цель",
    "goalgen.skip.no_series": "ничего не измерено",
    "goalgen.skip.no_direction": "в каталоге не записано, какое направление лучше для этого "
                                 "маркёра, поэтому цель не предлагается вовсе — вместо цели, "
                                 "направленной не туда",
    "goalgen.skip.too_few_points": "меньше трёх измерений — это не тренд",
    "goalgen.skip.too_short_a_window": "все измерения укладываются в шесть месяцев",
    "goalgen.skip.dates_unreadable": "даты измерений не читаются как даты, поэтому неизвестно, какой срок они охватывают",
    "goalgen.skip.already_there": "лучшее значение там же, где текущее",
    "goalgen.skip.society_withdrew_the_target": "ассоциация отозвала свой ориентир",
    "goalgen.skip.nothing_to_go_on": "ни опубликованного ориентира, ни пригодного ряда, ни коридора",
    "goalgen.title": "Предложенные цели",
    "goalgen.none": "Поддержанная применимая клиническая цель не предложена. Это не доказывает, что цель не нужна; дополнительные измерения сами по себе не восполняют клиническое основание.",
    "goalgen.skipped_h": "Для чего цель не предложена и почему",
    "goalgen.src.guideline": "клиническое руководство",
    "goalgen.src.personal_best": "ваш собственный максимум",
    "goalgen.src.reference": "лабораторный коридор",
    "web.goalgen.h": "Пусть приложение предложит цель",
    "web.goalgen.intro": "Оно читает то, что вы измерили, и то, что публикуют клинические "
                         "ассоциации, и предлагает ориентир для каждого маркёра, для которого "
                         "хватает оснований. Каждая строка говорит, откуда взято число. Пока не "
                         "нажмёте «Сохранить», ничего не записывается.",
    "web.goalgen.btn": "Предложить цель",
    "web.goalgen.save": "Сохранить отмеченные",
    "web.goalgen.saved": "Записано в вашу цель — целей: {n}.",
    "web.goalgen.now": "сейчас",
    "web.goalgen.reached": "вы здесь уже были",
    "web.goalgen.pick": "источник",

    # ── генетическая составляющая липидного профиля (PCSK9 + Лп(а)) ──────
    "lipidgen.title": "Генетическая составляющая липидного профиля",
    "lipidgen.headline.carrier": "Носительство защитного варианта потери функции PCSK9 есть. "
                                 "Часть картины по ЛПНП — наследственность, а не привычки; это "
                                 "объясняет низкое значение, но не заменяет его измерение.",
    "lipidgen.headline.not_carrier": "Защитного варианта PCSK9 среди прочитанных нет. Это обычный "
                                     "ответ, а не находка: значит, измеренный ЛПНП стоит сам за себя.",
    "lipidgen.headline.unread": "Позиции PCSK9 не прочитаны, поэтому сказать о них пока нечего — "
                                "и это не то же самое, что «там ничего нет».",
    "lipidgen.headline.no_genome": "Геном сейчас не читается, поэтому о PCSK9 не сказано ничего — ни «есть», ни «нет». Причина и что с ней делать — в состоянии генома наверху вкладки.",
    "lipidgen.how_to_read": "Два факта, которые по отдельности читаются неверно. Носительство "
                            "варианта потери функции PCSK9 говорит, какая часть картины по ЛПНП "
                            "задана при рождении. Лп(а) не виден остальной липидограмме — он тоже "
                            "задан при рождении, не двигается вместе с тем, с чем двигается ЛПНП, "
                            "и нормальная панель при высоком Лп(а) — это нормальная панель, "
                            "прошедшая мимо находки. Ни то, ни другое не расчёт риска и не повод "
                            "начинать или отменять терапию.",
    "lipidgen.copies.0": "не носитель — буфера от этого варианта нет; измеренный ЛПНП стоит сам за себя",
    "lipidgen.copies.1": "одна копия — пожизненно более низкий ЛПНП и заметно меньший риск ИБС",
    "lipidgen.copies.2": "две копии — тот же эффект, сильнее; очень редко, и стоит подтвердить другим методом",
    "lipidgen.lpa.h": "Липопротеин(а)",
    "lipidgen.lpa.order_it": "Не измерен. Лп(а) имеет смысл измерить ОДИН раз в жизни — уровень "
                             "в основном задан при рождении и дальше почти не меняется — и момент "
                             "для этого ДО решения о липидснижающей терапии, а не после. Просить "
                             "в нмоль/л: пересчёт из мг/дл неточен, потому что размер изоформы "
                             "апо(a) у разных людей разный.",
    "lipidgen.lpa.estimate_limit": "Полигенная оценка Лп(а) — это генетическая ОЦЕНКА, и заменить "
                                   "измерение она не может. Уровень определяется в основном числом "
                                   "повторов KIV-2 внутри LPA — это структурный вариант "
                                   "числа копий, который короткие чтения и SNP-чипы видят плохо. "
                                   "Пометка «Moderate» у этой модели в каталоге — это и есть тот "
                                   "предел, а не недоработка каталога.",
    "lipidgen.lpa.measured": "измерено {value} {unit} · {date}",
    "lipidgen.lpa.above": "выше границы {ref}",
    "lipidgen.waiting_h": "Прочитано, но здесь не интерпретируется",
    "lipidgen.unread": "не прочитано",
    "lipidgen.carrier": "носитель",
    "lipidgen.not_carrier": "не носитель",
    "web.genome.lipidgen_h": "Липиды — то, что унаследовано",
    "web.genome.nav_lipids": "Липиды",

    # ── web: prescriptions ───────────────────────────────────────────────
    "web.meds.title": "Назначения (редактируемые)",
    "web.meds.note": "Добавленные тут назначения входят в вашу схему и участвуют в сверке и предложениях анализов.",
    "web.meds.drug": "Препарат",
    "web.meds.drug_placeholder": "напр. Аторвастатин",
    "web.meds.dose": "Доза",
    "web.meds.dose_placeholder": "20 мг",
    "web.meds.comment": "Заметка",
    "web.meds.comment_placeholder": "показание/комментарий",
    "web.meds.status": "Статус",
    "web.meds.status_active": "принимается",
    "web.meds.status_paused": "пауза",
    "web.meds.status_stopped": "отменён",
    "web.meds.not_current": "не текущее: {status}",
    "web.meds.add": "Добавить",
    "web.meds.remove": "удалить",
    "web.meds.empty": "Пока пусто.",
    "web.meds.enter_name": "Введите препарат",
    "web.meds.added_attention": "Добавлено — есть на что обратить внимание",
    "web.meds.removed": "Удалено",

    # ── web: personal metrics ────────────────────────────────────────────
    "web.metrics.device_label": "Основное устройство",
    "web.metrics.device_none": "Нет носимого устройства",
    "web.metrics.profile_note2": "Это предпосылки, которые приложение не может вывести и не станет придумывать. Без пола десяток референсных интервалов не показывается, а не угадывается; без года рождения не читаются возрастные строки бланка; без роста нет ИМТ; а там, где одно и то же измерили два прибора, отвечает названный здесь. «Нет устройства» — тоже ответ, и больше об этом не спросят.",
    "web.metrics.panel_label": "Референсная панель для перцентилей",
    "web.metrics.panel_from_genome": "{value} — определена по вашему геному ({date})",
    "web.metrics.panel_stated": "{value} — задана вручную, поверх того, что говорит геном",
    "web.metrics.panel_unknown": "не определена — перцентили считаются по панели по умолчанию и говорят об этом. Она выясняется при подготовке генома, а не ответом на вопрос здесь.",
    "web.metrics.missing_head": "Ещё не записано — и чего это стоит",
    "web.metrics.title": "Личные показатели здоровья",
    "web.metrics.sex": "пол",
    "web.metrics.sex_label": "Пол",
    "web.metrics.male": "муж",
    "web.metrics.female": "жен",
    "web.metrics.age": "возраст",
    "web.metrics.height": "рост, см",
    "web.metrics.height_label": "Рост, см",
    "web.metrics.bmi": "ИМТ",
    "web.metrics.profile_btn": "Поля профиля",
    "web.metrics.add_btn": "Добавить измерение",
    "web.metrics.birth_year": "Год рождения",
    "web.metrics.profile_note": "Сохраняется в ваших измерениях. ИМТ считается из роста и последнего веса.",
    "web.metrics.profile_saved": "Профиль сохранён ✓",
    "web.metrics.name_placeholder": "ВСР",
    "web.metrics.add_note": "Сохраняется в ваших измерениях. Тренды и ИМТ обновятся сразу.",

    # ── web: the bullet board "now → goal" ───────────────────────────────
    "web.bullet.title": "Сейчас → цель",
    "web.bullet.good": "цель достигнута или в норме",
    "web.bullet.warn": "в коридоре нормы, но до цели не дошло",
    "web.bullet.crit": "вне референсного коридора",
    "web.bullet.none": "нет данных",
    "web.bullet.no_target": "цели нет",
    "web.bullet.target": "цель {value}",
    "web.bullet.src_goal": "заданная вами цель",
    "web.bullet.src_ref": "граница коридора лаборатории",
    "web.bullet.src_norm": "общая рекомендация",
    "web.bullet.src_own": "выведено из ваших собственных данных",
    "web.bullet.legend_notch": "засечка — цель",
    "web.bullet.legend_zone": "зона цели",
    "web.bullet.group.body": "Состав тела",
    "web.bullet.group.metabolism": "Метаболизм",
    "web.bullet.group.bones": "Кости",
    "web.bullet.group.fitness": "Форма и восстановление",
    "web.bullet.group.other": "Прочее",
    # The `match` lists below are NOT text: they are the labels as they arrive from the
    # profile, and the page groups the rows by matching them. They read the same in every
    # language on purpose — translating them would break the grouping, not the wording.
    "web.bullet.match.body": "Вес|Доля жира|Мышечная масса|ИМТ",
    "web.bullet.match.metabolism": "HOMA-IR|Инсулин натощак|Триглицериды|ЛПНП|Аполипопротеин "
                                   "B|Мочевая кислота",
    "web.bullet.match.bones": "Ионизир. кальций|Остеокальцин|Паратгормон|25-OH витамин D3",
    "web.bullet.match.fitness": "VO₂max|Пульс покоя|ВСР (rMSSD)|Шаги в день|Сон|Глубокий сон|Время "
                                "засыпания",
    "web.bullet.match.hero": "Доля жира|Мышечная масса|HOMA-IR",

    # ── web: lifestyle ───────────────────────────────────────────────────
    "web.life.title": "Образ жизни",
    "web.life.ok": "в норме",
    "web.life.warn": "внимание",
    "web.life.bad": "ниже цели",
    "web.life.none": "—",
    "web.life.stable": "стабильно",
    "web.life.trend_3m": "{delta} за 3 мес",
    "web.life.card_meta": "послед. {date} · сглаж. {smooth} · с {since}",
    "web.life.rebuilding": "пересобираю…",
    "web.life.garmin_done": "Garmin обновлён: {metrics} метрик ({range})",
    "web.life.garmin_nights": "ночей сна {n}",
    "web.life.garmin_preserved": "сохранено из прежнего файла: {n}",
    "web.life.fitness_score": "индекс отображения /100",
    "web.life.hero": "{label} · цель {target}",
    "web.life.no_wearable": "Данных носимых устройств пока нет.",
    "web.life.shifted_h": "Что сдвинулось за 3 месяца",
    "web.life.right_way": "В нужную сторону:",
    "web.life.needs_attention": "Требует внимания:",
    "web.life.no_trends": "Пока недостаточно данных для трендов.",
    "web.life.waist": "Талия, см",
    "web.life.waist_placeholder": "напр. 104",
    "web.life.date": "Дата",
    "web.life.date_placeholder": "ГГГГ-ММ-ДД",
    "web.life.waist_save": "Записать",
    "web.life.waist_note": "единственный показатель для ручного ввода",
    "web.life.waist_metric": "Талия",
    "web.life.waist_unit": "см",
    "web.life.enter_waist": "Введите объём талии, см",
    "web.life.group_anthro": "Антропометрия и состав тела",
    "web.life.group_activity": "Активность",
    "web.life.group_recovery": "Восстановление и вегетатика",
    "web.life.workouts_h": "Тренировки за всё время",
    "web.life.wk_last_year": "последний год: {year}",
    "web.life.wk_hours_total": "{hours} ч всего",
    "web.life.wk_hours": "{hours}ч",

    # ── web: the lifestyle brief ─────────────────────────────────────────
    "web.brief.sections_h": "Подробные выводы",
    "web.brief.review_badge": "пересмотреть",
    "web.brief.actions_h": "Сохранённый план и заметки",
    "web.brief.needs_review": "справка требует пересмотра",
    "brief.review.status.ok": "в норме",
    "brief.review.status.low": "ниже нормы",
    "brief.review.status.high": "выше нормы",
    "brief.review.status.unknown": "без нормы",
    "brief.review.value": "{value}{unit} от {date}, {status}",
    "brief.review.no_before": "замеров до этого не было",
    "brief.review.row": "{name}: {before} → {after}",
    "brief.review.no_brief": "В этом профиле нет справки по образу жизни.",
    "brief.review.no_block": "В справке нет блока «{block}».",
    "brief.review.nothing": "Ни один блок справки не требует пересмотра.",
    "brief.review.no_changes": "ни у одного маркёра этого блока нет замеров после этой даты",
    "brief.review.title": "Пересмотр «{title}» (блок {block})",
    "brief.review.reviewed": "Формулировку проверяли {reviewed}; самый свежий наблюдаемый замер — от {newest}.",
    "brief.review.request_h": "Задание для ассистента:",
    "brief.review.request": "Пересмотрите, пожалуйста, один блок моей справки по образу жизни (profile/lifestyle_brief.json): блок «{block}», «{title}».\n\nЕго формулировку последний раз проверяли {reviewed}. С тех пор пришли такие замеры маркёров, за которыми он следит:\n{changes}\n\nНа что смотреть, словами автора: {hint}\n\nТекущая формулировка с живыми токенами:\n{body}\n\nРешите, следует ли его вывод из этих замеров. Если да — скажите об этом и поставьте этому блоку «reviewed» сегодняшней датой. Если нет — перепишите только этот блок: сохраните все токены {{{{lab:…}}}}, чтобы числа оставались живыми, не пишите чисел руками, сохраните оговорки и поставьте «reviewed» сегодняшней датой.",
    "web.brief.review_btn": "Проверить",
    "web.brief.review_all": "Проверить, что изменилось",
    "web.brief.review_h": "Что пришло после проверки формулировки {reviewed}",
    "web.brief.review_moved": "перешёл из «{from}» в «{to}»",
    "web.brief.review_explain": "Числа внутри блока обновляются сами; пересмотр решает, следует ли из этих замеров его вывод. Если да — нажмите «Формулировка по-прежнему верна». Если нет — передайте блок ассистенту с заданием ниже.",
    "web.brief.review_copy": "Скопировать задание для ассистента",
    "web.brief.review_copied": "Задание в буфере обмена. В нём ваши данные — вставляйте его только туда, где готовы их хранить.",
    "web.brief.review_copy_failed": "Буфер обмена закрыт для этой страницы; задание показано ниже — выделите его и скопируйте.",
    "web.brief.new_data": "Появились новые данные после последней правки формулировок:",
    "web.brief.block_dates": "текст от {reviewed}, данные от {newest}",
    "web.brief.still_true": "Формулировка всё ещё верна",
    "web.brief.numbers_note": "Числа пересчитаны автоматически — пересмотра требуют выводы. "
                              "Попросите ассистента обновить справку.",
    "web.brief.dropped_h": "Снятые тревоги — чего делать не надо",
    "web.brief.compiled": "Формулировки от {date}; числа подставляются из профиля при каждом "
                          "открытии.",

    # ── web: genome ──────────────────────────────────────────────────────
    "web.genome.title": "Геном — комплексный анализ",
    "web.genome.sections": "Разделы генома",
    "web.genome.nav_findings": "Находки",
    "web.genome.nav_sources": "Источники",
    "web.genome.findings_none": "Находок нет: либо геном не читается, либо ни один источник ничего не отметил. Что именно — сказано в состоянии генома наверху.",
    "web.genome.findings_note": "Сначала классификации ClinVar — по категории и статусу проверки. Это не ранжирование личного риска. Откройте вариант, чтобы посмотреть чтение и его контекст.",
    "web.common.close": "закрыть",
    "web.genome.nav_summary": "Сводка",
    "web.genome.nav_updates": "Обновления",
    "web.genome.nav_risks": "Риски (PGS)",
    "web.genome.nav_longevity": "Долголетие",
    "web.genome.nav_clinvar": "ClinVar",
    "web.genome.nav_locus": "Поиск локуса",
    "web.genome.pick_h": "В папке несколько файлов — какой из них ваш геном?",
    "web.genome.pick_why": "Пока выбор не сделан, не читается ни один локус: разделы ниже пусты не потому, что в геноме ничего нет. Выбор сохраняется и больше не спросится.",
    "web.genome.pick_btn": "Это мой геном",
    "web.genome.chosen_gone": "Выбранного файла больше нет на месте: {path}",
    "web.genome.set_aside": "Отложено как выборка из генома:",
    "web.genome.why.sites_only": "прочитано по списку позиций",
    "web.genome.why.annotated_copy": "копия с аннотацией",
    "web.genome.why.declared": "помечено как производное",
    "web.genome.assembly": "сборка {name}",
    "web.genome.sample": "образец {name}",
    "web.genome.db_connected": "база подключена",
    "web.genome.db_not_connected": "база не подключена",
    "web.genome.db_after_script": "геномная часть отвечает, когда подключён полный VCF — "
                                 "как его получить, описано в "
                                 "`scholion doc preparing-the-genome`",
    "web.genome.path_open": "{name} — открыто",
    "web.genome.path_closed": "{name} — закрыто: {why}",
    "web.genome.intro": "Здесь собраны находки по геному и их источники. Ваши данные остаются на устройстве.",
    "web.gene_card.diagnosis_caution": "Это не диагноз.",
    "web.gene_card.gout_caution": "Это не диагноз подагры.",
    "web.gene_card.literature_caution": "Это не исчерпывающий поиск литературы.",
    "web.gene_card.finding_reading_limit": "Список не исключает второй вариант, делеции/дупликации и непрочитанные участки.",
    "web.genome.interpretation_note": "Генетические находки помогают в разговоре с врачом. Связь из исследования сама по себе не устанавливает диагноз, не заменяет измерения и не определяет поведение, реакцию на стресс или дозу препарата.",
    "web.genome.updates_h": "Обновления баз",
    "web.genome.updates_note": "сверить геном со свежей ClinVar и показать, что нового",
    "web.genome.prs_h": "Полигенные риски (PGS)",
    "web.genome.longevity_h": "Долголетие",
    "web.genome.clinvar_h": "Клинически значимые находки (ClinVar)",
    "web.genome.locus_h": "Поиск любого локуса",
    "web.genome.locus_placeholder": "rsID или ген, напр. rs4149056 или CFTR",
    "web.genome.find": "Найти",
    "web.genome.unknown_gene": "Ген не найден в справочнике координат.",
    "web.genome.loci": "локусы:",
    "web.genome.genotype": "генотип",
    "web.genome.coverage": "покрытие {value}",
    "web.genome.assumed_ref": "строки на этой позиции нет — референс или не прочитано",

    # ── web: polygenic scores ────────────────────────────────────────────
    "web.prs.not_ready": "Полигенные баллы ещё не рассчитаны.",
    "web.prs.above_average": "выше среднего в популяции ({pop})",
    "web.prs.low_coverage": "покрытие ниже 90% — ориентировочно",
    "web.prs.stat_traits": "признаков",
    "web.prs.stat_reliable": "надёжных",
    "web.prs.stat_high": "выше среднего (≥80)",
    "web.prs.scale_note": "Шкала — позиция в популяции (0–100 перцентиль), НЕ вероятность болезни.",
    "web.prs.high_h": "Заметно выше среднего (скрининг)",
    "web.prs.all_h": "Все признаки по категориям",
    "web.prs.evidence_unknown": 'Уровень не указан',
    "web.prs.evidence_default": 'Модели без отдельной метки имеют исследовательский уровень. В подробностях указан уровень каждой модели.',
    "web.prs.legend": "Зелёный ≤20 · синий середина · оранжевый ≥80.",
    "web.prs.no_model": "нет модели",

    # ── web: longevity ───────────────────────────────────────────────────
    "web.longevity.not_ready": "Слой долголетия ещё не построен.",
    "web.longevity.apoe_status": "APOE — статус",
    "web.longevity.apoe_favourable": "Благоприятный генотип: ниже риск Альцгеймера, ассоциирован с "
                                     "долголетием, обычно снижает ЛПНП.",
    "web.longevity.apoe_e4": "Есть ε4-компонент — повышенный риск Альцгеймера/ССЗ; обсудить с "
                             "врачом.",
    "web.longevity.apoe_generic": "ε2/ε3/ε4 определяют по этим двум SNP.",
    "web.longevity.what_is_apoe": "APOE — самый изученный ген этого слоя: одна и та же пара позиций определяет и вариант, связанный с риском болезни Альцгеймера, и вариант, который чаще встречается у долгожителей. Это фактор, а не диагноз, и он ничего не говорит о том, что уже произошло.",
    "web.longevity.technical": "Как это посчитано",
    "web.longevity.stored_note": "Заметка, записанная при построении слоя",
    "web.longevity.action_h": "Что с этим делать",
    "web.longevity.no_action": "ничего делать не нужно — это знание, а не назначение",
    "web.longevity.found_h": "Что нашлось",
    "web.longevity.quiet_h": "Проверено и без эффекта в эту сторону",
    "web.longevity.nothing_found": "Ни один из проверенных маркёров не дал носительства в сторону долголетия. Это обычный ответ, а не находка.",
    "web.longevity.confidence.curated": "источник: курируемый каталог",
    "web.longevity.confidence.high": "источники: сильные",
    "web.longevity.confidence.medium": "источники: средние",
    "web.longevity.confidence.low": "источники: слабые",
    "web.longevity.carries": "несёт аллель",
    "web.longevity.stat_checked": "вариантов проверено",
    "web.longevity.stat_carrier": "нереференсные чтения в каталоге ассоциаций",
    "web.longevity.stat_genes": "генов",
    "web.longevity.key_markers_h": "Ключевые маркёры",
    "web.longevity.by_gene_h": "Значимые носительства по генам",
    "web.longevity.by_gene_note": "Литературный каталог: вы носитель варианта, изучавшегося при "
                                  "долголетии. Направление большинства ассоциаций не закодировано "
                                  "— навигатор по генам, не оценка риска.",

    # ── web: ClinVar findings ────────────────────────────────────────────
    "web.clinvar.not_run": "ClinVar-аннотация ещё не запускалась.",
    "web.clinvar.nothing": "Значимых находок не извлечено",
    "web.clinvar.experts": "эксперты",
    "web.clinvar.several_labs": "неск. лабораторий",
    "web.clinvar.actionable_of": 'Всего записей: {total}. Из них {primary} относятся к патогенным вариантам, реакции на лекарства, повышенному риску или защитным вариантам.',
    "web.clinvar.intro": 'Откройте карточку гена, чтобы узнать, какой вариант обнаружен у вас и что известно о его влиянии на здоровье.',
    "web.clinvar.w_pathogenic": "патогенные",
    "web.clinvar.w_pgx": "фармакогенетика",
    "web.clinvar.w_risk": "факторы риска",
    "web.clinvar.show_weak": 'Другие ассоциации и варианты с неопределённым значением ({n})',

    # ── web: checking the databases for updates ──────────────────────────
    "web.updates.never": "Проверки обновлений базы ещё не записаны.",
    "web.updates.last_check": "Последняя проверка:",
    "web.updates.nothing_new": "Ничего нового с прошлой проверки.",
    "web.updates.new_h": "Новые находки ({n})",
    "web.updates.changed_h": "Изменилась классификация ({n})",
    "web.updates.check_btn": "Обновить ClinVar",
    "web.updates.in_progress": "идёт проверка…",
    "web.updates.downloading": "Скачиваю свежую ClinVar и сверяю с вашим геномом — это несколько "
                               "минут.",
    "web.updates.failed": "Проверка не завершилась (код {code}).",

    # ── web: the assistant tab ───────────────────────────────────────────
    "web.assistant.title": "Ассистент — необязательный слой",
    "web.assistant.works_without": "приложение работает без ассистента",
    "web.assistant.everything_local": "Все числа, флаги, тренды, фармакогенетика, «второе мнение» "
                                      "и чеклист следующего забора считаются кодом на вашей "
                                      "машине. Ни интернет, ни языковая модель для этого не нужны.",
    "web.assistant.scan_lead": "Проверено сканом собственного кода при открытии этой страницы:",
    "web.assistant.network_lead": "Приложение может обратиться наружу только по вашей команде, и "
                                  "уходит при этом сам запрос — название препарата, rsID, — а не "
                                  "профиль и не геном:",
    "web.assistant.ingest_hosts": "Скрипты подготовки данных, которые вы запускаете руками (сборка "
                                  "генома, обновление справочников), скачивают с: {hosts}.",
    "web.assistant.engine_does": "Считает код",
    "web.assistant.adds": "Добавляет ассистент",
    "web.assistant.curated_h": "Тексты, которые пишет ассистент",
    "web.assistant.curated_note": "Формулировки курирует ассистент, числа в них подставляет движок "
                                  "в момент показа — поэтому цифры в этих текстах не устаревают, а "
                                  "формулировка помечается как требующая пересмотра, когда "
                                  "появляются данные новее её.",
    "web.assistant.connect_h": "Как подключить модель",
    "web.assistant.connected": "подключён",
    "web.assistant.ready": "готов к подключению",
    "web.assistant.missing": "не найден",
    "web.assistant.absent": "нет",
    "web.assistant.stale": "нужен пересмотр",
    "web.assistant.fresh": "свежий",
    "web.assistant.updated": "обновлено {date}",
    "web.assistant.no_date": "даты нет",
    "web.assistant.tab_of": "вкладка «{tab}»",
    "web.assistant.review_blocks": "пересмотреть: {blocks}",
    "web.assistant.collect_btn": "Собрать контекст и скопировать",
    "web.assistant.context_warning": "Собранный текст содержит ваши персональные медицинские "
                                     "данные — вставляйте его только туда, где вы согласны их "
                                     "хранить.",
    "web.assistant.collecting": "собираю…",
    "web.assistant.collect_failed": "не получилось",
    "web.assistant.copied": "скопировано в буфер",
    "web.assistant.collected": "{chars} символов · сохранено: {path}",
    "web.assistant.toast_clipboard": "Контекст в буфере — вставьте в диалог с моделью",
    "web.assistant.toast_file": "Контекст сохранён в файл",

    # ── web: вкладка «Справочник» ────────────────────────────────────────
    "web.tab.guide": "Справочник",
    "web.guide.title": "Справочник",
    "web.guide.intro": "Цвета, подписи и термины интерфейса. Интерпретации личных результатов показаны рядом с результатами на соответствующих экранах.",

    "web.guide.sources_h": "Откуда взято число",
    'web.guide.sources_body': 'У измерений сохраняются даты и записанное происхождение. У генетических пояснений — литературные источники и базы данных, доступные при раскрытии доказательств. Личные результаты отделены от справочных знаний; числа вычисляются локально независимо от подключения ассистента.',

    "web.guide.status_h": "Цвета и значки",
    "web.guide.status_intro": "Одни и те же пять значков повторяются почти на каждой странице. Цвет никогда не бывает единственным сигналом — рядом всегда стоит число и подпись, так что значок остаётся читаемым, даже если цвет неразличим.",
    "web.guide.status_good_label": "норма",
    "web.guide.status_good_why": "Цель достигнута, или цели нет, а значение — внутри "
                                 "референсного коридора.",
    "web.guide.status_warning_label": "внимание",
    "web.guide.status_warning_why": "Внутри референсного коридора, но личная цель ещё не "
                                    "достигнута — либо фармакогенетический эффект, о котором "
                                    "стоит помнить, но не тревожный сигнал.",
    "web.guide.status_critical_label": "критично",
    "web.guide.status_critical_why": "Вне референсного коридора лаборатории, либо тревожный "
                                     "сигнал, поднятый из вашего же профиля.",
    "web.guide.status_near_label": "у границы",
    "web.guide.status_near_why": "Значение находится внутри референсного диапазона, около его границы.",
    "web.guide.status_unknown_label": "нет данных",
    "web.guide.status_unknown_why": "Пока не о чем судить — не измерено, либо не найдено в "
                                    "ваших файлах.",
    "web.guide.status_three_note": "Три состояния отображения: норма, внимание, критично. «У границы» обозначает значение около границы диапазона; «Нет данных» — отсутствие измерения.",

    "web.guide.tour_h": "Что на каждой странице",
    'web.guide.tour_overview': 'Карта человека, раскрываемые выводы по системам и годовая динамика фенотипа вместе. Выделенные заголовки открывают карточки внимания. Генетика и образ жизни доступны по ссылкам в собственных разделах. Кнопки открывают лист на приём и изменения с сохранённого разбора.',
    'web.guide.tour_labs': 'Актуальные лабораторные измерения сгруппированы по системам. У каждой группы указано число измерений и отклонений; при раскрытии видны значения и их история.',
    "web.guide.tour_genome": "Полигенные риски как перцентили в популяции, варианты, связанные "
                             "с долголетием, находки ClinVar в вашем геноме, проверка на то, "
                             "что изменилось со времени последнего чтения ClinVar, и поиск по "
                             "гену или rsID.",
    "web.guide.tour_lifestyle": "Показатели с носимых устройств на фоне личной цели, полоса "
                                "«сейчас → цель» по каждому показателю и история тренировок.",
    'web.guide.tour_second_opinion': 'Фигура и радар показывают системы организма. В системе доступны текущие анализы, динамика, пояснения к генам, связанные назначения и обоснованные сопоставления. Сначала показаны функция гена и доступная интерпретация варианта, затем доверие и раскрываемые доказательства.',
    "web.guide.tour_assistant": "Подключена ли языковая модель, что ей можно и нельзя видеть, "
                                "и как её подключить, если хочется более развёрнутых "
                                "формулировок поверх тех же чисел.",

    "web.guide.terms_h": "Термины",
    "web.guide.term_prs_label": "PRS, перцентиль",
    "web.guide.term_prs_body": "Полигенный балл, переведённый в позицию в референсной "
                               "популяции, от 0 до 100. Не диагноз и не вероятность болезни — "
                               "перцентиль говорит только о месте в распределении, не больше. "
                               "Построен в основном на когортах европейского происхождения; вне "
                               "этой популяции точность перцентиля ниже.",
    "web.guide.term_pgx_label": "Фармакогенетика (PGx)",
    "web.guide.term_pgx_body": "Как собственный генотип в нескольких хорошо изученных генах "
                               "(CYP2C9, CYP2C19, SLCO1B1 и другие) меняет вероятный характер "
                               "обработки конкретного препарата организмом — быстрее, "
                               "медленнее, либо с повышенным риском побочного эффекта. "
                               "Фармакогенетический флаг — повод задать врачу конкретный "
                               "вопрос, а не инструкция менять дозу самостоятельно.",
    "web.guide.term_clinvar_label": "Категории ClinVar",
    "web.guide.term_clinvar_body": "Находки в геноме сгруппированы по тому, что о них говорит "
                                   "ClinVar: патогенные (вызывающие болезнь), связанные с "
                                   "реакцией на препарат, факторы риска или защитные — "
                                   "показаны первыми; неопределённая значимость и просто "
                                   "ассоциации — самые слабые, наименее применимые на практике "
                                   "категории — спрятаны за «показать ещё», чтобы не заслонять "
                                   "остальное.",
    "web.guide.term_confidence_label": "Надёжность чтения генома",
    "web.guide.term_confidence_body": "Генотип может быть вызван напрямую из данных "
                                      "секвенирования, либо — в позиции без известного варианта "
                                      "— подтверждён как референс явным вызовом 0/0, что не то "
                                      "же самое, что позиция, которой в файле попросту нет. "
                                      "Низкое покрытие в вызванной позиции отмечено на месте, "
                                      "рядом с числом, на которое оно влияет.",
    "web.guide.term_sources_label": "Локальное и публичное",
    "web.guide.term_sources_body": "«Локальное» — это файл, уже лежащий на этой машине: ваши "
                                   "анализы, ваш геном, ваши назначения. «Публичное» — "
                                   "справочная база, к которой обращаются по сети, чтобы их "
                                   "истолковать: ClinVar — для значимости вариантов, RxClass — "
                                   "для классов препаратов, Ensembl — для координат. Движок "
                                   "никогда не отправляет содержимое ваших файлов в публичный "
                                   "источник — только запрос, например название препарата или "
                                   "rsID.",

    "web.guide.footer": "У каждого экрана есть собственная оговорка о том, что он может "
                        "сказать, а что нет. Эта страница — карта по интерфейсу, а не замена "
                        "этим оговоркам, и не медицинская консультация.",

    # ── web: workout types (the key is the identifier Garmin sends) ──────
    "web.workout.Running": "Бег",
    "web.workout.Tennis": "Теннис",
    "web.workout.Swimming": "Плавание",
    "web.workout.Cycling": "Велосипед",
    "web.workout.Walking": "Ходьба",
    "web.workout.Hiking": "Хайкинг",
    "web.workout.SnowSports": "Лыжи/сноуборд",
    "web.workout.HighIntensityIntervalTraining": "Силовые тренировки",
    "web.workout.TraditionalStrengthTraining": "Силовые тренировки",
    "web.workout.FunctionalStrengthTraining": "Функциональная",
    "web.workout.Pickleball": "Пиклбол",
    "web.workout.Golf": "Гольф",
    "web.workout.Rowing": "Гребля",
    "web.workout.Yoga": "Йога",
    "web.workout.Pilates": "Пилатес",
    "web.workout.MindAndBody": "Разум-тело",
    "web.workout.MixedCardio": "Кардио",
    "web.workout.Elliptical": "Эллипс",
    "web.workout.PaddleSports": "Падл",
    "web.workout.Other": "Прочее",

    # ── the local server: what it answers a request with ─────────────────
    "server.pick.labs": "Выберите папку с файлом labs.json",
    "server.pick.labs_docs": "Выберите папку с PDF лабораторных исследований",
    "server.pick.medications": "Выберите папку с назначениями врача",
    "server.pick.med_docs": "Выберите папку с PDF назначений врача",
    "server.pick.metrics": "Выберите папку с показателями здоровья",
    "server.pick.genome": "Выберите папку с геномными данными (VCF)",
    "server.pick.default": "Выберите папку с данными",
    "server.pick.macos_only": "Нативный диалог доступен только на macOS — впишите путь вручную.",
    "server.pick.failed": "не удалось открыть диалог",
    "server.pick.empty_path": "пустой путь",
    "server.deny.foreign_host": "запрос адресован не локальному имени",
    "server.deny.cross_site": "межсайтовый запрос отклонён",
    "server.bad_content_length": "некорректный Content-Length",
    "server.body_too_large": "тело запроса больше {bytes} байт",
    "server.bad_body": "тело запроса — не корректный JSON; ничего не сделано",
    "server.internal_error": "внутренняя ошибка сервера; подробности — в консоли, где запущен "
                             "scholion serve",
    "server.no_studies_folder": "Не выбрана папка исследований.",
    "server.no_labs_folder": "Не выбрана папка исследований. Нажмите «📁 Папка исследований».",
    "server.context_not_saved": "не удалось сохранить: {error}",
    "server.update.no_bcftools": "Нет bcftools в PATH приложения. Запустите update_check.sh из "
                                 "терминала, где доступен brew.",
    "server.update.not_in_this_delivery": 'Обновление ClinVar — шаг подготовки генома, а эта поставка не несёт набора инструментов подготовки. Шаг выполняется из дерева исходников — `scholion doc preparing-the-genome` его называет. Обновить саму программу — другое: `scholion version`.',
    "server.update.no_shell": 'Обновление ClinVar запускает shell-скрипт, а на этой машине нет `bash`. Всё остальное работает; обновление нужно запускать там, где есть shell.',
    "server.selfcheck_skipped": "(самопроверка анализов пропущена: {error})",
    "core.sources_unreadable": "не удаётся прочитать profile/sources.json (там записаны ваши папки данных и файлы генома): {error}. Ответ из папок по умолчанию не дан — там могут лежать не ваши файлы. Исправьте файл (это JSON) или уберите его в сторону, чтобы вернуться к умолчаниям.",
    "server.already_running": "Scholion уже запущен: {url} — открываю в браузере.",
    "server.no_free_port": "Не удалось занять порт в диапазоне {first}–{last}. Закройте лишние окна "
                           "приложения и запустите снова.",
    "server.port_busy": "Порт {wanted} занят — запускаюсь на свободном порту {chosen}.",
    "server.listening": "Scholion: {url}  (Ctrl+C для остановки)",
    "server.profile": "Профиль: {path}",
    "server.stopped": "Остановлено.",
    # --- external command-line tools (scholion tools) ---------------------
    "tools.title": "**Внешние инструменты**",
    "tools.intro": "Сам разбор работает на стандартной библиотеке — и чтение файла вариантов "
                   "тоже: без индекса он читается один раз от начала до конца, и этого хватает на "
                   "каталог локусов, фармакогенетику на нём и `scholion acmg-scan`. Отдельные "
                   "программы нужны для остального: искать внутри файла, собрать геном из "
                   "чтений, измерить покрытие, аннотировать против всего ClinVar. Ниже — что "
                   "есть, а чего нет; у каждого набора написано, что он даёт.",
    "tools.manager_found": "менеджер пакетов: {name}",
    "tools.no_manager": "Поддерживаемый менеджер пакетов не найден. Эта команда умеет Homebrew "
                        "(brew.sh) и conda/mamba — оба ставят в ваш домашний каталог. Поставьте "
                        "один из них или установите инструменты так, как принято в вашей системе.",
    "tools.sudo_never": "Ничего здесь не просит прав администратора.",
    "tools.state_missing": "не хватает: {n}",
    "tools.optional": "  (необязательно)",
    "tools.system": "часть системы; на macOS приходит с `xcode-select --install`",
    "tools.all_present": "Всё на месте.",
    "tools.will_run": "Недостающее установили бы эти команды:",
    "tools.routes_header": "Известные способы поставить недостающее — какой бы менеджер ни появился:",
    "tools.other_route": "✗ {tool} — пакета для {manager} нет. Другой путь: {command}",
    "tools.no_route": "✗ {tool}: проверенной команды установки нет — этот ставится руками.",
    "tools.later": "`scholion tools` покажет картину снова, `scholion tools --install` поставит "
                   "базовый набор.",
    "doc.list_header": "Документы, которые едут внутри пакета:",
    "doc.list_hint": "  scholion doc <имя>          напечатать\n"
                     "  scholion doc <имя> --path   где лежит на диске",
    "doc.unknown": "Документа «{name}» в этой сборке нет. Есть: {known}",
    "tools.see_later": "Для демо ставить больше нечего. Когда дойдёт до настоящего генома, "
                       "`scholion tools` скажет, какие внешние программы нужны.",
    "cli.bare_hint": "Scholion — ваши медицинские данные, сверенные друг с другом, на вашей машине.\n\n"
                     "  scholion init --demo   разложить синтетический профиль и осмотреться\n"
                     "  scholion overview      главный экран, когда профиль есть\n"
                     "  scholion --help        все команды",
    "tools.not_confirmed": "Установка не подтверждена — ничего не запускалось.",
    "tools.offline": "Выставлен SCHOLION_OFFLINE: установка ходит в сеть, поэтому ничего не "
                     "запускалось.",
    "tools.running": "→ {command}",
    "count.programs.one": "{n} внешней программы",
    "count.programs.few": "{n} внешних программ",
    "count.programs.many": "{n} внешних программ",
    "tools.init_intro": "На этой машине пока нет: {programs}. Без полного набора VCF нельзя ни "
                        "прочитать, ни проиндексировать:",
    "tools.not_a_tty": "Не спрашиваю — это не интерактивный терминал. Запустите "
                       "`scholion tools --install`, когда будет удобно.",
    "tools.ask": "Установить сейчас? [y/N] ",
    "tools.yes_words": "y,yes,д,да",
    "tools.declined": "Пропускаю. `scholion tools --install` сделает это позже; больше ничего не "
                      "меняется.",
    "tools.installed_ok": "✓ установлено: {tools}",
    "tools.install_failed": "✗ по-прежнему нет: {tools}",
    "genome.refused_head.unnamed": 'ответа на этой позиции нет, и почему — сказано ниже.',
    "genome.refused_head.not_on_chip": 'этой позиции на чипе нет.',
    "genome.refused_head.no_call": 'проба на чипе есть, и вызова она не дала.',
    "genome.refused_head.array_unreadable": "Файл массива доступен, но не прочитан. Оценка генома по нему недоступна.",
    "genome.refused_head.no_coordinates_for_assembly": 'в каталоге нет координаты этого локуса для сборки вашего файла.',
    "genome.refused_head.no_call_in_vcf": 'позиция прочитана, генотип не определён.',
    "genome.refused_head.malformed_genotype": 'поле генотипа на этой позиции разобрать не удалось.',
    "genome.refused_head.not_in_this_callset": 'варианта такого типа в этом файле быть не может.',
    "genome.refused_head.called": 'читатель вернул строку и не вернул с ней генотипа.',
    "genome.refused_head.called_array": 'чип вызвал здесь, и значение не дошло до этой строки.',
    "genome.refused_head.called_array_ambiguous": 'чип вызвал здесь, на локусе, неоднозначном по цепи.',
    "genome.refused_head.confirmed_ref": 'позиция прочитана и совпала с референсом.',
    "genome.refused_head.assumed_ref": 'строки на этой позиции нет.',
    "genome.refused_head.reported": 'значение пришло из отчёта, а не из файла.',
    "genome.refused_head.curated": 'это курируемая запись, а не чтение ваших данных.',
    "genome.refused_head.unrecognised_format": 'здесь лежит файл в форме, которую никто не опознал.',
    "genome.refused_head.no_array": 'файла массива тоже нет.',
    "genome.refused_head.plain": 'геномный файл на месте, несжатый, и искать по нему нельзя.',
    "genome.refused_head.gzip_not_bgzip": 'геномный файл сжат обычным gzip, по которому индекс искать не умеет.',
    "genome.refused_head.not_identified": 'вход опознать не удалось.',
    "genome.refused_head.offline": 'для этого нужна была сеть, а её нет.',
    "genome.refused_head.unreachable": 'до источника не достучались.',
    "genome.no_call_in_vcf": 'вызыватель дошёл до этой позиции и не смог решить: в поле генотипа стоит `./.`. Это no-call — не референс и не вариант.',
    "genome.malformed_genotype": 'в поле генотипа стоит «{value}» — это не генотип в понятной читателю форме. Ничего из него не предполагается.',
    'genome.refused_head.other_variant_at_position': 'на этой координате стоит другой вариант, и строка относится не к этому локусу.',
    'genome.other_variant_at_position': 'строка на этой позиции в файле есть, и она про другой вариант: локус записан как {expected}, в файле — {found}. Генотип, прочитанный из такой строки, принадлежал бы чужому варианту под именем этого локуса, поэтому не читается ничего. Что это закрывает: набор вариантов, нормализованный так же, или строка самого локуса.',
    'genome.refused_head.reference_mismatch': 'референсное основание на этой координате не то, с которым записан локус.',
    'genome.reference_mismatch': 'локус записан с референсным основанием {expected}; строка, найденная на его координате, несёт {found}. Это свойство файла, а не человека — другая сборка или другая нормализация, — и генотип, прочитанный поверх этого, был бы догадкой. Не читается ничего. Что это закрывает: файл с объявленной сборкой или те же варианты, нормализованные к референсу каталога.',
    'genome.refused_head.indel_not_read': 'подтверждённого генотипа для этого представления вставки, делеции или повтора нет.',
    'genome.refused.indel_not_read': 'Координата известна ({where}), известно и событие: {event}. В VCF такое событие записывается на одно основание выше, с опорой на предыдущее основание, парой аллелей разной длины — и читатель, который берёт эту координату и сравнивает по одному основанию с каждой стороны, находит там чужую строку или ничего и назвал бы это ничего «референсом». Не читается ничего, референс не предполагается. Что отвечает на вопрос: сама строка — `bcftools view -H -r {region} <файл>` показывает, что колл-программа записала на этих двух основаниях, — или скан по аннотации ClinVar (`scholion clinvar`), который читает событие так, как оно записано, если позиция аннотирована.',
    'genome.event.deletion': 'делеция',
    'genome.event.duplication': 'дупликация',
    'genome.event.insertion': 'вставка',
    'genome.event.delins': 'делеция-вставка',
    'genome.event.indel': 'изменение длины (аллели разной длины)',
    'genome.event.multi_base': 'замена нескольких оснований',
    "genome.not_in_this_callset": 'этот файл — каллсет, разложенный по типам вариантов, и варианта такого типа в нём нет. Отсутствие строки здесь не значит референс: файл в принципе не мог нести этот ответ.',
    "genome.imputed_call": 'этот генотип ВМЕНЁН — выведен по референсной панели, а не наблюдён в вашем образце. Файл сам помечает это в столбце FILTER.',
    "genome.filtered_call": 'вызыватель пометил эту строку: FILTER={value}. Она не прошла контроль качества, и показана, а не спрятана.',
    "genome.imputed_short": 'вменён, не наблюдён',
    "genome.filtered_short": 'помечен вызывателем как {value}',
    "genome.called_array": 'вызвано с массива',
    "genome_status.array_connected": '**Подключён генотипирующий массив** — {vendor}, {markers} позиций.',
    "genome_status.array_ceiling": 'Это не геном: чип несёт пробу для выбранных позиций и не читает ничего между ними, поэтому локус без пробы не был опрошен, а не «оказался референсом».',
    "genome_status.callset_whole_genome": 'Широта: {per_mb} наблюдённых вариантов на мегабазу в трёх межгенных окнах — это согласуется с полногеномным секвенированием.',
    'genome_status.callset_exome': 'Широта: {per_mb} наблюдаемых вариантов на мегабазу в трёх межгенных окнах и {coding_per_mb} на мегабазу в трёх гено-насыщенных — это форма ЭКЗОМА. Кодирующая часть генома прочитана, остальное не читалось вовсе, и отсутствие строки вне гена не является свидетельством референса.',
    'limits.scope.input_exome': 'Вход: экзом — кодирующая часть генома прочитана, межгенное пространство не читалось. Известные патогенные варианты в кодирующей последовательности здесь отвечаемы. Что не отвечаемо: глубоко интронные и регуляторные варианты, изменения числа копий и структурные перестройки, и любой вопрос, которому нужны данные по всему геному. Какие именно гены покрыты — свойство самого анализа, а не этого файла; закрывает это манифест анализа.',
    'narrow.path_closed_exome': 'Этот путь закрыт для экзома. Веса полигенной шкалы и её референсное распределение построены на данных по всему геному; просуммированные по кодирующим двум процентам, они дают не низкий процентиль, а число, за которым нет распределения. Что это закрывает: полногеномный набор вариантов.',
    'narrow.exome_boundary': 'Прочитано из экзома: кодирующая последовательность просмотрена, остальной геном — нет. Молчание здесь относится только к кодирующим вариантам; глубоко интронные и регуляторные изменения, а также изменения числа копий и структурные перестройки, находятся за пределами того, что этот файл может нести. Какие гены покрыл сам анализ, здесь не измерено; установил бы это манифест анализа.',
    "genome_status.callset_panel": 'Широта: {per_mb} наблюдённых вариантов на мегабазу — намного ниже полногеномного секвенирования. Это генотипирующая панель, разложенная в VCF, и вопросы, которым нужны полногеномные данные, по ней не отвечаются.',
    "genome_status.callset_sparse": 'Широта: {per_mb} наблюдённых вариантов на мегабазу — это скрининг, а не геном. Большая часть генома здесь не покрыта строками, и отсутствие строки не является свидетельством референса.',
    "genome_status.callset_imputed_panel": '{share} % строк этого файла ВМЕНЕНЫ — выведены по референсной панели, а не наблюдены. Наблюдённых остаётся {per_mb} на мегабазу. Импутация — модель, а модель не измерение.',
    "genome_status.callset_partial_callset_indels": 'В этом файле ТОЛЬКО ИНДЕЛЫ — ни одной подстановки в первых двадцати тысячах строк. Все SNV каталога из него нечитаемы, и отсутствие строки на SNV значит, что файл не может нести ответ, а не что вы совпадаете с референсом.',
    "genome_status.callset_partial_callset_snvs": 'В этом файле ТОЛЬКО ПОДСТАНОВКИ — ни одного индела в первых двадцати тысячах строк. Вставки и делеции из него нечитаемы.',
    "genome_status.foreign_vcf_compressed": '  · {path} — это VCF в обёртке, по которой читатели не умеют искать (имя об этом не говорит, а байты говорят). Пересжать и проиндексировать: `gunzip -c {path} | bgzip -c > genome.vcf.gz && tabix -p vcf genome.vcf.gz` (для bzip2 — `bunzip2 -c`).',
    "genome_status.foreign_vcf_spreadsheet": '  · {path} — это VCF, который открыли в таблице и пересохранили: строки шапки взяты в кавычки, колонки больше не разделены табуляцией. Возьмите исходную выгрузку у провайдера, а не чините эту копию.',
    "genome_status.foreign_genotype_table": '  · {path} — таблица генотипов (строка на позицию, без шапки VCF). Это читаемые данные, и эта сборка их пока не читает; формат назван здесь, а не выдан за «генома нет».',
    "genome_status.foreign_variant_table": '  · {path} — табличная выгрузка вариантов провайдера, не VCF. Это читаемые данные, и эта сборка их пока не читает.',
    "genome_status.foreign_cg_var_table": '  · {path} — таблица `var` Complete Genomics. Родной конвертер вендора делает из неё VCF: `cgatools mkvcf --beta --reference <ref.crr> --variant-file {path}`.',
    "limits.scope.input_panel": 'Вход: генотипирующая панель, разложенная в VCF — {per_mb} наблюдённых вариантов на мегабазу, доля от того, что даёт секвенирование. Выбранные позиции отвечают; геном между ними не прочитан.',
    "limits.scope.input_sparse": 'Вход: разреженный каллсет — {per_mb} наблюдённых вариантов на мегабазу. Это скрининг, а не геном: на большинстве позиций строки нет, и её отсутствие не свидетельствует о референсе.',
    "limits.scope.input_imputed_panel": 'Вход: каллсет, ВМЕНЁННЫЙ на {share} % — генотипы выведены по референсной панели, а не наблюдены в вашем образце. Наблюдённых остаётся {per_mb} на мегабазу. Перцентиль или скрининг, построенный на этом, опирается на модель, а ошибки модели в её выводе не видны.',
    "limits.scope.input_partial_callset_indels": 'Вход: каллсет, содержащий ТОЛЬКО ИНДЕЛЫ. Все однобуквенные подстановки каталога из этого файла нечитаемы — не отсутствуют у вас, а нечитаемы. Запросите у провайдера вторую половину каллсета.',
    "limits.scope.input_partial_callset_snvs": 'Вход: каллсет, содержащий ТОЛЬКО ПОДСТАНОВКИ. Вставки и делеции из этого файла нечитаемы.',
    "limits.scope.input_unmeasured": 'Вход: геномный файл, широту которого измерить не удалось. Ничего ниже не исходит из того, что он покрывает весь геном — это не установлено.',
    "genome.refused_head.called_strand_ambiguous": 'чип вызвал здесь, на локусе, аллели которого комплементарны друг другу.',
    "genome.called_array_ambiguous": 'вызвано с массива — неоднозначно по цепи',
    "ingest_labs.date_not_the_draw": 'бланк не печатает дату забора; точка записана на {date} — это дата назначения анализов, самое большее на день-два раньше, и названа здесь потому, что бланк не выдаёт её за дату забора',
    "tabular.assumed_ref": 'в каллсете нет строки на этой позиции — либо референс, либо здесь ничего не прочитано. Файл различить их не может.',
    "tabular.not_in_file": 'этой позиции в файле нет вовсе — она не несена, поэтому о ней ничего не установлено ни в ту, ни в другую сторону.',
    "tabular.no_call": 'строка в файле есть, генотипа в ней нет.',
    "tabular.called_container_vcf": 'прочитано из VCF, пришедшего сжатым в контейнере, — одним проходом по всему файлу, потому что для каталога такого размера индекс не нужен.',
    "tabular.called_genotype_table": 'прочитано из таблицы выбранных позиций, а не из генома: локус, строки для которого здесь нет, не был опрошен.',
    "genome.refused_head.not_in_file": 'этой позиции в том файле нет вовсе.',
    "genome.refused_head.assumed_ref_tabular": 'в этом каллсете строки на этой позиции нет.',
    "genome.refused_head.no_tabular": 'читаемой таблицы или контейнера тоже не нашлось.',
    "genome.refused_head.called_table": 'таблица вызвала здесь, и значение не дошло до этой строки.',
    "genome.refused_head.container_vcf": 'в контейнере лежит VCF, и прочитать его не удалось.',
    "genome.refused_head.genotype_table": 'таблицу генотипов прочитать не удалось.',
    "genome.refused_head.unreadable": 'файл на месте и не прочитался.',
    "genome.refused_head.no_tabular_source": 'читаемой таблицы или контейнера здесь нет.',
    "genome.called_table": 'прочитано из таблицы выбранных позиций',
    "genome_status.tabular_container": '**Подключён VCF, пришедший в контейнере** — читается одним проходом по всему файлу, а не поиском, потому что в нынешнем виде его нельзя проиндексировать. Вариантов {variants}, на мегабазу {per_mb}.',
    "genome_status.tabular_table": '**Подключена таблица генотипов** — {rows} строк выбранных позиций, из них локусов каталога {present}.',
    "genome_status.tabular_ceiling": 'Это не геном: таблица несёт те позиции, которые кто-то решил типировать, и ничего между ними, поэтому локус без строки не был опрошен, а не «оказался референсом».',
    "limits.scope.input_tabular_container": 'Вход: каллсет, пришедший в контейнере и читаемый одним проходом, а не поиском — вариантов {variants}, на мегабазу {per_mb}. Что эта широта позволяет — тот же вопрос, что для любого каллсета, и он измерен выше, а не предположен.',
    "limits.scope.input_genotype_table": 'Вход: таблица выбранных позиций — {rows} строк. Это не геном: позиции, которые никто не типировал, не прочитаны, и отсутствие строки не свидетельствует о референсе.',
    "narrow.path_closed_genotype_table": 'Этот путь закрыт для таблицы генотипов. В файле {rows} позиций, которые кто-то решил типировать, и ничего между ними, поэтому «ничего не найдено» означало бы только, что эти позиции отрицательны. Предсказательная ценность панели выбранных позиций по редким патогенным вариантам низка (BMJ 2021: 4,2 % для BRCA1/2; Moscarello 2019: 40 % отправленных на подтверждение вариантов ложны), и от смены формата файла она не растёт. Останется закрытым до появления частотного порога и ярлыка качества входа.',
    "narrow.path_closed_panel": 'Этот путь закрыт для генотипирующей панели. Измерено на этом файле: {per_mb} наблюдённых вариантов на мегабазу, тогда как полногеномное секвенирование даёт полторы тысячи и больше. Чип не перестаёт быть чипом оттого, что пришёл в виде VCF, и «ничего не найдено» здесь означало бы только, что выбранные позиции отрицательны (BMJ 2021: 4,2 % для BRCA1/2; Moscarello 2019: 40 % ложных). Останется закрытым до появления частотного порога и ярлыка качества входа.',
    "narrow.path_closed_sparse": 'Этот путь закрыт для разреженного каллсета. Измерено на этом файле: {per_mb} наблюдённых вариантов на мегабазу — это скрининг, а не геном. На большей части генома строк здесь нет вовсе, поэтому «ничего не найдено» было бы утверждением о файле, а не о вас.',
    "narrow.path_closed_imputed_panel": 'Этот путь закрыт для вменённого каллсета. {share} % строк этого файла выведены по референсной панели, а не наблюдены в вашем образце; наблюдённых остаётся {per_mb} на мегабазу. Находка, вычитанная из вывода модели, — находка модели, а не измерение вас.',
    "narrow.path_closed_partial_callset_indels": 'Этот путь закрыт для каллсета, содержащего только инделы. Все однобуквенные подстановки из этого файла нечитаемы — не отсутствуют у вас, а нечитаемы, — поэтому скрининг по нему сообщил бы об отсутствии вариантов, которых он и не мог увидеть. Запросите у провайдера вторую половину каллсета.',
    "narrow.path_closed_partial_callset_snvs": 'Этот путь закрыт для каллсета, содержащего только подстановки. Вставки и делеции из этого файла нечитаемы, поэтому скрининг по нему сообщил бы об отсутствии вариантов, которых он и не мог увидеть.',
    "narrow.path_closed_unmeasured": "Оценка полного генома недоступна: полнота входного файла не установлена. Непрочитанная позиция не является отрицательным результатом.",
    # ---- цель, заданная врачом (задача 170) ----
    "store.target_need_marker": 'нужен показатель',
    "store.target_needs_set_by": 'цели нужен автор (--set-by): цифра, за которой никто не стоит, позже прочитается как собственная цель продукта, а продукт целей не задаёт. Ничего не записано.',
    "store.target_needs_set_on": 'цели нужен день, когда она задана (--set-on ГГГГ-ММ-ДД), а «{value}» им не является: рамку лечения без даты не отличить от прошлогодней. Ничего не записано.',
    "store.target_needs_bound": 'цели нужна цифра: --low и/или --high для диапазона либо --value для одного числа. Ничего не записано.',
    "store.target_low_above_high": 'нижняя граница {low} выше верхней {high}; ничего не записано.',
    "store.target_marker_unknown": 'показатель «{marker}» неизвестен, и цель стояла бы рядом с пустотой — ничего не записано. Возможно, имелось в виду: {did_you_mean}.',
    "store.target_unit_required": "Для цели нужна единица измерения. Допустимые единицы для {marker}: {accepted}.",
    "store.targets_what": 'Цели, заданные лечащим врачом, записаны с его слов — кем и когда. ЛИЧНОЕ. Не выводятся, флагом не считаются.',
    "store.no_targets_file": 'ни одной цели пока не записано',
    "store.target_none_for": 'для «{marker}» цель не записана',
    "target.spec_range": '{low}–{high}',
    "target.spec_max": '≤{high}',
    "target.spec_min": '≥{low}',
    "target.spec_value": '{value}',
    "target.beside": 'цель {spec}, задана: {set_by}, {set_on}',
    "target.side_above": 'выше',
    "target.side_below": 'ниже',
    "target.discuss": 'в коридоре, но {side} цели {spec}, заданной {set_on} ({set_by}) — обсудить на приёме?',
    "target.outside_and_flagged": '{side} цели, и коридор это уже отмечает',
    "target.within": 'в пределах цели',
    "target.list_none": 'Целей, заданных врачом, не записано. Цель вносится, а не выводится: `scholion target set <показатель> --low … --high … --unit … --set-by "…" --set-on ГГГГ-ММ-ДД`.',
    "target.list_title": '**Цели, заданные врачом:** {targets}',
    "target.list_line": '{name}: цель {spec} — задана: {set_by}, {set_on}',
    "target.now": 'сейчас {value} ({date})',
    "target.now_none": 'измерений этого показателя пока нет',
    "target.frame_note": 'Цель — рамка лечения, внесённая со слов врача и здесь не выводимая. Выход за неё — не дефицит и не флаг, а вопрос, который стоит взять на приём.',
    "count.targets.one": '{n} цель',
    "count.targets.few": '{n} цели',
    "count.targets.many": '{n} целей',
    "web.target.h": 'Цели, заданные врачом',
    "web.target.form_h": 'Записать цель, которую задал врач',
    "web.target.add_toggle": 'Цель врача',
    "web.target.marker": 'Показатель',
    "web.target.low": 'от',
    "web.target.high": 'до',
    "web.target.value": 'или одно число',
    "web.target.unit": 'Единица',
    "web.target.set_by": 'Кем задана',
    "web.target.set_on": 'Когда',
    "web.target.note": 'Заметка',
    "web.target.save": 'Сохранить цель',
    "web.target.remove": 'Убрать',
    "web.target.fill_required": 'Нужны показатель, цифра, кем и когда задана',
    "web.target.saved": 'цель записана ✓',
    "web.target.removed": 'цель убрана',
    "web.target.none": 'Целей, заданных врачом, не записано. Цель вносится с его слов — продукт своих не предлагает.',
    "web.target.beside": 'цель {spec}',
    "web.target.provenance": 'задана: {set_by}, {set_on}',
    "web.target.now": 'сейчас {value} ({date})',
    "web.target.now_none": 'измерений пока нет',
    "web.target.within": 'в пределах цели',
    "web.target.side_above": 'выше',
    "web.target.side_below": 'ниже',
    "web.target.discuss": 'в коридоре, но {side} цели — обсудить на приёме?',
    "web.target.outside_and_flagged": '{side} цели, и коридор это уже отмечает',
    "web.target.discuss_h": 'В коридоре, но вне цели врача',
    "web.target.discuss_none": 'Все записанные цели достигнуты — или сравнивать пока не с чем.',
    "web.target.lg_corridor": 'коридор',
    "web.target.lg_target": 'цель',
    "web.target.frame_note": 'Цель — рамка лечения, внесённая со слов врача и здесь не выводимая. Выход за неё — не дефицит и не флаг, а вопрос, который стоит взять на приём.',
    "store.date_source_unknown": '«{value}» — не источник, из которого может прийти дата. Принимаются: {accepted}. Значение, которого никто не объявлял, будет отрисовано так, будто оно что-то значит.',
    "labs.date_source_ordered": '· дата НАЗНАЧЕНИЯ, а не забора',
    "labs.date_source_filename": '· дата из ИМЕНИ ФАЙЛА, а не с бланка',
    "near.moved_approximate_date": '⚠ и как минимум одна точка этого ряда ({dates}) датирована не бланком — датой назначения или именем файла. Сдвиг, измеренный между двумя днями, один из которых бланк не печатал, — сдвиг неопределённой величины.',
    "limits.date_unrecorded_what": 'Для {n} лабораторных точек не записано, откуда взялась их дата.',
    "limits.date_unrecorded_why": 'Они попали в профиль до того, как продукт стал это фиксировать. Не утверждается ни что они датированы забором, ни что с ними что-то не так — запись просто молчит, а «наверное, с бланка» есть ровно то предположение, которое этот слой отказывается делать.',
    "limits.date_unrecorded_closes": 'запускать нечего. Точки, добавленные с этого момента, несут свой источник, а повторная загрузка папки с бланками перепишет те, что пришли из неё.',
    # ── Task 195: the page's grammar — heads, facts, tables, statuses ──
    "web.status.critical": "вне нормы",
    "web.status.warning": "внимание",
    "web.status.good": "в норме",
    "web.status.nodata": "нет данных",
    "web.common.go_tab": "Открыть: {tab}",
    "web.common.show_more": "Нажмите, чтобы показать текст целиком",
    "web.table.marker": "Показатель",
    "web.table.value": "Сейчас",
    "web.table.ref": "Норма",
    "web.table.date": "Дата",
    "web.source.line_h": "Источники",
    "web.header.local_badge_short": "локально",
    "web.header.menu": "Справочник, ассистент, версия",
    "web.tab.medicines": "Лечение",
    "count.genes_unread.one": "{n} целевой ген не прочитан из генома",
    "count.genes_unread.few": "{n} целевых гена не прочитаны из генома",
    "count.genes_unread.many": "{n} целевых генов не прочитано из генома",
    "web.page.overview.q": 'Ваше состояние: динамика изменений и системы, на которые стоит обратить внимание.',
    "web.page.radar.q": "Каждая система организма перед визитом к врачу: что вне нормы, что на неё действует, что спросить.",
    "web.page.labs.q": "Ваши анализы: что сейчас вне нормы и как менялось каждое значение.",
    "web.page.genome.q": "На что может ответить файл вашего генома и что в нём найдено.",
    "web.page.medicines.q": "Что вы принимаете сейчас, что отменено и как новый препарат сочетается с вашим геномом, анализами и списком.",
    "web.page.lifestyle.q": "Как меняются тело, активность и восстановление, и что делать дальше.",
    "web.page.assistant.q": "Приложение работает без языковой модели. Здесь сказано, что модель добавляет и как её подключить.",
    "web.overview.fact_index": "индекс здоровья",
    "web.overview.fact_abnormal": "вне нормы, из всех показателей",
    "web.overview.fact_systems": "системы, требующие внимания",
    "web.overview.fact_tests": "предложения анализов",
    "web.overview.more_in_labs": "Остальные — на вкладке «Анализы»: {n}",
    "web.labs.fact_abnormal": "вне нормы, из всех",
    "web.labs.fact_within": "в пределах нормы",
    "web.labs.fact_latest": "последний анализ",
    "web.labs.out_h": "Вне нормы",
    "web.labs.none_out": "Ни один показатель не выходит за пределы нормы.",
    "web.second.fact_index_since": "индекс здоровья; {date} было {score}",
    "web.second.fact_questions": "вопросы врачу",
    "web.second.since": "было {score} ({date})",
    "web.second.verdict_out": "Вне нормы: {out}. Измерено: {measured}/{total}.",
    "web.second.verdict_in": "Всё измеренное в пределах нормы. Измерено: {measured}/{total}.",
    "web.second.verdict_nodata": "Измерений по этой системе пока нет.",
    "web.second.gen_h": "в панели: {positions}; прочитано: {read}; названный аллель найден: {found}",
    "web.second.gen_absent": "Не найдено у вас, позиция прочитана: {genes}",
    "web.second.gen_unread": "Не прочитано: {genes}",
    "web.second.gen_list": "Список генов системы: прочитано {read}/{total}; находок: {findings}",
    "web.second.more": "Подробнее: все позиции панели, баллы, заметки",
    "web.second.how_to_read": "Как читать блок",
    "web.system.for_patient": "Для пациента",
    "web.system.for_clinician": "Для врача",
    "web.system.fact_score": "балл системы",
    "web.system.fact_measured": "показателей измерено",
    "web.system.fact_found": "позиций с названным аллелем",
    "web.system.genetics_detail": "Список генов, все позиции и баллы",
    "web.system.genetic_summary": "Сводка генетической панели",
    "web.system.next_h": "Следующие шаги",
    "web.panel.fact_positions": "позиции панели",
    "web.panel.fact_genes": "гены",
    "web.panel.fact_studies": "позиции с исследованием",
    "web.panel.fact_signed": "подписано врачом",
    "web.genome.fact_actionable": 'записи в основных категориях ClinVar',
    "web.genome.fact_prs_high": "шкалы заметно выше среднего",
    "web.genome.fact_long": "генов в литературном каталоге долголетия",
    "web.genome.set_aside_h": "Отложенные файлы",
    "web.meds.fact_current": "принимаются сейчас",
    "web.meds.fact_stopped": "отменены или на паузе",
    "web.meds.current_h": "Принимаются сейчас",
    "web.meds.past_h": "Отменённые и на паузе",
    "web.meds.status.stopped": "отменено",
    "web.meds.status.paused": "на паузе",
    "web.meds.status.not_in_scheme": "нет в схеме",
    "web.meds.status.course": "курс",
    "web.meds.status.active": "принимается",
    "web.meds.status.finished": "завершено",
    "web.drug.names_h": "Как ищется название препарата",
    "web.life.no_workouts": "В выгрузке нет тренировок.",
    "web.assistant.how_checked": "Как это проверено",
    "web.assistant.no_curated": "Текстов, написанных ассистентом, пока нет.",
    "web.guide.tour_medicines": "Что вы принимаете и что отменено, и проверка нового препарата по геному, анализам и списку.",
    "clinvar.sig.pathogenic": "Патогенный",
    "clinvar.sig.likely_pathogenic": "Вероятно патогенный",
    "clinvar.sig.uncertain_significance": "Значение не определено",
    "clinvar.sig.likely_benign": "Вероятно доброкачественный",
    "clinvar.sig.benign": "Доброкачественный",
    "clinvar.sig.conflicting_classifications_of_pathogenicity": "Противоречивые оценки",
    "clinvar.sig.conflicting_interpretations_of_pathogenicity": "Противоречивые оценки",
    "clinvar.sig.drug_response": "Ответ на препарат",
    "clinvar.sig.risk_factor": "Фактор риска",
    "clinvar.sig.protective": "Защитный",
    "clinvar.sig.association": "Ассоциация",
    "clinvar.sig.affects": "Влияет",
    "clinvar.sig.other": "Другое",
    "clinvar.sig.not_provided": "Не указано",
    "clinvar.sig.confers_sensitivity": "Повышает чувствительность",
    "clinvar.sig.likely_risk_allele": "Вероятный аллель риска",
    "clinvar.sig.established_risk_allele": "Установленный аллель риска",
    "clinvar.sig.uncertain_risk_allele": "Неопределённый аллель риска",
    "clinvar.sig.low_penetrance": "Низкая пенетрантность",
    # ── 0.5.2: rings loading, the menu's update entries, ClinVar drug responses in words ──
    "web.body.rings_loading": "генетические кольца загружаются",
    "web.menu.check_update": "Проверить обновление",
    "web.menu.recompute": "Пересчёт после обновления",
    "web.caution.badge": "красный флаг",
    "web.caution.action": "Что делать:",
    "web.caution.basis": "{drug} · {gene} {rsid}: {genotype} · уровень доказательности {level}",
    "web.caution.source": "Источник: {source}",
    "web.rx.more_genes": "Другие гены, которые источник связывает с препаратом",
    "web.rx.context_h": "Гены системы, на которую действует препарат",
    "web.second.quiet_h": "\u041e\u0441\u0442\u0430\u043b\u044c\u043d\u044b\u0435 \u0441\u0438\u0441\u0442\u0435\u043c\u044b \u0438 \u043f\u0430\u043d\u0435\u043b\u0438",
    "web.second.pgx_fold": "Препараты, на которые повлиял бы генотип, если их назначат",
    "web.menu.theme": "Тема: {theme}",
    "web.theme.system": "как в системе",
    "web.theme.light": "светлая",
    "web.theme.dark": "тёмная",
    "web.menu.checking": "Спрашиваю реестр…",
    "clinvar.response": "{drug}: ответ на препарат — {kind}",
    "clinvar.response_kind.efficacy": "эффективность",
    "clinvar.response_kind.dosage": "дозировка",
    "clinvar.response_kind.metabolism": "метаболизм",
    "clinvar.response_kind.pk": "фармакокинетика",
    "clinvar.response_kind.toxicity": "токсичность",
    "clinvar.response_kind.other": "другое",
    "phenotype.label.NM": "нормальный метаболизатор",
    "phenotype.label.IM": "промежуточный метаболизатор",
    "phenotype.label.PM": "медленный метаболизатор",
    "phenotype.label.RM": "быстрый метаболизатор",
    "phenotype.label.UM": "ультрабыстрый метаболизатор",
    "phenotype.function.normal": "нормальная функция",
    "phenotype.function.decreased": "сниженная функция",
    "phenotype.function.poor": "низкая функция",
    "phenotype.function.increased": "повышенная функция",
    "phenotype.qualifier.likely": "вероятно {label}",
    "phenotype.qualifier.possible": "возможно {label}",
    # ── 0.5.2: the version and the update, for a person and inside an assistant's session ──
    "tool.sch_version.description": "КАКАЯ СБОРКА ОТВЕЧАЕТ и вышла ли новее. Вызывайте в начале сессии. Сообщает, с какой версией данные работали последний раз и что просят пересчитать выпуски между ними, затем — есть ли в реестре пакетов более новая сборка (запрос не чаще раза в сутки и никогда без сети) и как она ставится в этом окружении. Ничего не пишет. Если новая сборка вышла, скажите человеку и спросите, прежде чем вызывать sch_update.",
    "tool.sch_update.description": "УСТАНАВЛИВАЕТ новую сборку Scholion в это окружение (pip, pipx или uv — как было установлено). Вызывайте только после того, как человек сказал «да» в этом разговоре, с confirm=true; без него ничего не ставится, а ответ говорит, что было бы выполнено. В рабочую копию исходников не ставит — предлагает git pull. После установки ассистента нужно перезапустить.",
    "tool.sch_update.param.confirm": "true — только после явного согласия человека на установку в этом разговоре",
    "tool.sch_recompute.description": "ЧТО ПЕРЕСЧИТАТЬ В ДАННЫХ ЧЕЛОВЕКА под эту сборку — и, по его согласию, пересчёт. Без confirm только читает: показывает шаги, которые просит каждый выпуск с версии данных, и то, чего не хватает самим файлам генома, с причиной по каждому, который выполниться не может. С confirm=true запускает готовые шаги в фоне; вызывайте так только после «да» в этом разговоре. Ход показывает повторный вызов без confirm. Под хостом, который запускает новый процесс на каждый вызов (Ouroboros Hub), только планирует и говорит об этом.",
    "tool.sch_recompute.param.confirm": "true — только после явного согласия человека запустить пересчёт в этом разговоре",
    "tool.sch_medications.description": "ТЕКУЩАЯ СХЕМА ЛЕЧЕНИЯ, как она записана в профиле: каждое назначение с дозой и пометкой, о каких из них эта сборка может ответить фармакогенетически. Читайте её прежде, чем говорить, что человек принимает, и всякий раз, когда sch_check_prescription или sch_second_opinion сравнили препарат с «текущими назначениями» — они называют те записи, о которых что-то нашли, а не весь список. Не просите человека перечислить схему вместо этого: схему, названную по памяти, не отличить от прочитанной. Ничего не записывает.",
    "tool.sch_genome_status.description": "СОСТОЯНИЕ ФАЙЛА ГЕНОМА: подключён ли файл вариантов, в какой сборке и как это установлено, есть ли индекс, какие вопросы этот вход открывает и в каких отказывает, и целевые гены без данных. Вызывайте прежде любого утверждения, которое зависит от файла; когда сборка не установлена — спросите человека, а не предполагайте её. Отказ здесь сказан о ФАЙЛЕ, а не о человеке. Ничего не записывает.",
    "tool.sch_selfcheck.description": "ПРОВЕРКА ЦЕЛОСТНОСТИ АРХИВА АНАЛИЗОВ: читает каждый бланк в папке против профиля и говорит, сколько бланков не удалось прочитать, сколько значений есть на бланке и нет в профиле и сколько расходятся. Запускайте прежде любого ОТРИЦАТЕЛЬНОГО утверждения об анализах — «не найдено в профиле» не значит «не сдавалось», а нечитаемый бланк нечитаем, а не отсутствует. Бланки перечитываются, поэтому на большом архиве это занимает время; пересобирается запись о том, с какого бланка пришла каждая точка, а ни одно лабораторное значение не меняется.",
    "tool.sch_selfcheck.param.full": "true — напечатать весь аудит вместо баннера: какие значения есть на бланке и отсутствуют в профиле, какие расходятся, какие бланки не удалось прочитать",
    "tool.sch_genome_status.param.updates": "true — напечатать, что последняя сверка со свежим ClinVar изменила для этого человека: находки, которые появились, ушли или были переклассифицированы, — вместо состояния файла",
    "tool.sch_analyze_labs.param.catalogue": "true — напечатать каталог маркёров: ключ, единица и диапазон каждого — вместо разбора; именно эти ключи принимает `markers`",
    "tool.sch_rules.param.levels": "true — напечатать, что означает каждый уровень доказательности A–E и какие из них допускают вывод, — вместо правил",
    "tool.sch_overview.param.snapshot": "true — напечатать голый снимок вместо экрана: чей это профиль, какие ключи маркёров и какие фармакогены в нём есть, по каким целевым генам нет данных",
    "rules.through_this_door": "**Через эту дверь.** Правила выше называют команды. Модель, у которой есть инструменты и нет оболочки, выполняет их такими вызовами:",
    "tool.sch_capabilities.description": "ЧТО УМЕЕТ ЭТА СБОРКА И ЧЕРЕЗ КАКУЮ ДВЕРЬ: каждая команда — что она делает, читает она или что-то меняет, и какой инструмент отвечает за неё здесь; а где инструмента нет — почему и что даёт то же самое. Вызывайте, когда человек просит то, чего не покрывает ни один инструмент этого списка, чтобы ответом было «это есть, в командной строке», а не догадка. Ничего не записывает.",
    "upgrade.session_note_host": "— Вышла Scholion {latest}, этот скилл работает на {installed}. Устанавливает и обновляет его хост ({host}), поэтому sch_update не вызывайте: скажите человеку, что новую сборку приносит каталог хоста.",
    "update.how.host": "Этот скилл устанавливает и обновляет его хост ({host}), а не Scholion: он работает в интерпретаторе хоста, и установка отсюда изменила бы Python хоста, а не собственное окружение скилла. Новую сборку приносит каталог хоста.",
    "upgrade.session_note": "— Вышла Scholion {latest}, в этой сессии работает {installed}. Скажите человеку и устанавливайте только после его согласия: sch_update с confirm=true или `scholion update --yes`.",
    "update.newer": "Вышла более новая Scholion: {latest} (эта сборка — {installed}).",
    "update.current": "Это самая новая Scholion: {installed}.",
    "update.cached": "(проверено за последние сутки — реестр спрашивается не чаще раза в сутки)",
    "update.how.install": "Установить здесь, когда человек согласится: `scholion update --yes` — будет выполнено `{command}`.",
    "update.how.tree": "Эта копия запущена из распакованного архива исходников, а не из установки и не из git-клона. `pip install --upgrade` обновил бы другую копию, а эту оставил бы как есть, поэтому отсюда ничего не устанавливается. Чтобы обновить её, скачайте новый выпуск с https://github.com/CrossRead/scholion/releases и распакуйте на её место или клонируйте репозиторий и обновляйте через `git pull`.",
    "update.how.source": "Это рабочая копия исходников; она обновляется из своего репозитория: `{command}`.",
    "update.installed": "Установлена Scholion {after} (была {before}). Перезапустите ассистента или `scholion serve`, чтобы работала новая сборка; если используется копия скилла, выполните `scholion skill --install`.",
    "update.already_current": "Ставить нечего: {installed} — актуальная версия.",
    "update.not_confirmed": "Ничего не установлено: обновление ставится только после согласия человека. Было бы выполнено `{command}`.",
    "update.failed": "Установка не завершилась (код {code}). Команда: `{command}`; последние строки:",
    "web.menu.install": "Установить обновление",
    "web.menu.install_confirm": "Установить Scholion {latest} в это окружение? После установки Scholion нужно перезапустить.",
    "web.menu.installing": "Устанавливаю…",
    "container.lifecycle_refused": "Операция с контейнером отклонена: {reason}",
    "container.lifecycle_pending": "Удаление контейнера {id} не завершено. Нужна локальная проверка и восстановление; данные не читаются.",
    "lifecycle.unreadable": "Не удалось прочитать или проверить {path}.",
    "lifecycle.absolute": "Нужен абсолютный путь хранилища: {path}.",
    "lifecycle.symlink": "Символическая ссылка делает владение неоднозначным: {path}.",
    "lifecycle.unavailable": "Объявленный источник недоступен: {path}.",
    "lifecycle.ownership": "Исключительное владение {path} не подтверждено. Перед экспортом или удалением проверьте хранилище и декларацию .scholion-owner.json.",
    "lifecycle.overlap": "Пути хранилищ пересекаются: {path} и {other}.",
    "lifecycle.shared": "На это хранилище ссылается другой контейнер: {path}.",
    "lifecycle.special": "Это не обычный файл с единственным владельцем (ссылка или специальный файл): {path}.",
    "lifecycle.environment": "Действуют явные переменные окружения для данных или генома. Уберите их перед операцией с зарегистрированным контейнером.",
    "lifecycle.destination": "Выберите новый файл архива в существующей папке вне всех контейнеров и источников; существующие файлы не заменяются.",
    "lifecycle.changed": "Опись изменилась. Дальнейшая запись остановлена; проверьте новый план.",
    "lifecycle.active": "Активный контейнер удалить нельзя. Сначала выберите другой.",
    "lifecycle.confirm": "Подтвердите точный ID и контрольную сумму свежей описи удаления.",
    "lifecycle.busy": "Уже идёт операция с контейнером или пересчёт. Дождитесь завершения. Оставшаяся блокировка требует локальной проверки, а не автоматического снятия.",
    "lifecycle.erase_warning": "Удаление включает исходные бланки, внешнее хранилище и кэш. Заранее сохраните отдельно первичку, которую обязаны хранить. Scholion не сможет отменить удаление.",
    "lifecycle.not_secure_erase": "Файлы удалены. Это не гарантированное физическое стирание: снимки ОС, резервные копии и ранее выгруженные архивы вне этой операции.",
    "lifecycle.partial": "Удаление не завершено ({error}). Возвращённая опись перечисляет удалённое; требуется локальное восстановление. Это не успешное удаление.",
    "lifecycle.io_error": "Операция не завершена ({error}); перед повтором проверьте локальный путь и журнал.",
    "lifecycle.patient_required": "Явно укажите зарегистрированный контейнер: --patient ID.",
    "panel.author_note": "Пояснение автора панели · уровень {level}",
    "acmg_scan.source_changed": "Исходный файл изменился во время сканирования. Новая таблица не сохранена. Повторите acmg-scan со стабильным входным файлом.",
    "genome.acmg_table_unverified": "Сохранённая таблица ACMG не может ответить о текущем геноме: {reason}. После проверки входного файла и образца повторите scholion acmg-scan. Это не отрицательный результат.",
    "genome.acmg_stale.metadata_unverified": "происхождение не подтверждено: метаданные отсутствуют, повреждены или созданы до проверки идентичности входа",
    "genome.acmg_stale.source_unavailable": "исходный VCF недоступен или не читается",
    "genome.acmg_stale.source_changed": "входной файл или его идентичность изменились",
    "genome.acmg_stale.table_changed": "изменились таблица или запись её происхождения",
    "genome.acmg_stale.sample_changed": "выбранный образец не совпадает с использованным при сканировании",
    "panel.author_list": "Весь список автора панели, включая ожидающие и отклонённые позиции",
    "panel.intake.title": "Чтения генотипов",
    "panel.intake.reference": "Справочник",
    "panel.intake.counts": "Позиций: {total} · Значение с источником: {read}. Раскройте строку, чтобы увидеть происхождение данных и ограничения.",
    "panel.intake.level": "Уровень {level}",
    "panel.intake.recorded": "Запись в профиле",
    "panel.intake.called": "Прочитано из локального файла",
    "panel.intake.unread": "Нет подтверждённого значения",
    "panel.patient_readings": "Прочитать позиции этого пациента",
    "panel.patient_readings_note": "Все позиции списка автора, с локальными чтениями или значениями, записанными в этом профиле с источником. Запись в профиле отмечена отдельно от текущего чтения файла. Это список чтений, не находок: генотип не меняет уровень доказательности или решение о включении в панель. Выводы и паспорта гипотез — в соответствующей карточке системы. Неразрешённые позиции не отправляются во внешний сервис.",
    "panel.reading.recorded": "Записанный генотип {genotype}, источник: {source}. По текущему геномному файлу не подтверждён.",
    "panel.value_only": "Влияние варианта не установлено (уровень E); биология гена отделена.",
    "panel.reading.position_not_resolved": "Позиция не разрешена локально; генотип не предполагался.",
    "panel.reading.indel_unsupported": "Вставки и делеции не читаются этой сборкой.",
    "panel.reading.input_unavailable": "Текущий геномный источник недоступен или отклонён; это не отрицательный результат.",
    "panel.reading.not_positively_read": "Положительного локального чтения нет: отсутствие строки, предположение или неопределённость — не референсный генотип.",
    "panel.reading.quality": "Оговорки чтения",
    "panel.intake.in_catalogue": "В каталоге",
    "panel.intake.waiting": "Ожидает включения — вывода нет",
    "panel.intake.refused": "Отклонено — вывода нет",
    "panel.intake.task": "Задача {task}",
    "panel.author_translation": "Английский перевод русского оригинала",
    "panel.author_opinion": "Мнение автора, не вывод Scholion и не индивидуальная рекомендация по лечению. Уровень доказательности не меняется.",
    "web.lifecycle.manage": "Экспорт / удаление",
    "web.lifecycle.destination": "Новый локальный архив (абсолютный путь)",
    "web.lifecycle.export": "Экспортировать контейнер",
    "web.lifecycle.preview": "Посмотреть опись удаления",
    "web.lifecycle.warning": "Исходные файлы тоже удаляются",
    "web.lifecycle.confirm": "Введите точный ID после проверки описи",
    "web.lifecycle.close": "Закрыть",
    "web.lifecycle.erase": "Удалить подтверждённый контейнер",
    "reference.level": 'Доверие Scholion к данным о варианте: {level}',
    "reference.gene": 'Функция гена: {text}',
    "reference.variant": 'Вариант / возможное влияние: {text}',
    "reference.gene_source": 'Источник функции гена: {source}',
    "reference.variant_source": 'Источник пояснения варианта: {source}',
    "reference.notice": 'Справка описывает ген или литературу, а не измеренный эффект у этого человека. Персональные выводы проходят отдельные клинические проверки.',
    "reference.gene_set": "В исследовании перечислена группа из {count} генов; их функции описаны отдельно.",
    "reference.gene_set_variant": "Список генов исследования не устанавливает, через какой ген действует каждый ассоциированный вариант.",
    "reference.resolved_gene": "Функция описана для уточнённого обозначения гена: {gene}.",
    "reference.gene_unknown": 'Функция гена пока не курирована.',
    "reference.variant_unknown": 'Конкретный механизм или влияние этого варианта пока не курированы. Одна функция гена их не устанавливает.',
    "reference.analytics": 'Аналитические проверки Scholion',
    'reference.gene_level': 'Уровень Scholion A–E относится к утверждению о варианте, а не к гену целиком.',
    'reference.variant_not_supplied': 'В строке гена конкретный вариант не задан; его механизм и индивидуальное влияние не устанавливаются по функции гена.',
    'gencc.assertion': 'GenCC: {disease} — {classification}; {moi}; {submitter}, {date}',
    'gencc.source': 'Достоверность связей ген–заболевание: экспорт GenCC {version}; {source}',
    'gencc.class.Definitive': 'Достоверная (устоявшаяся)',
    'gencc.class.Strong': 'Сильная',
    'gencc.class.Moderate': 'Умеренная',
    'gencc.class.Limited': 'Ограниченная',
    'gencc.class.Disputed Evidence': 'Оспариваемая',
    'gencc.class.Refuted Evidence': 'Опровергнутая',
    'gencc.class.No Known Disease Relationship': 'Связь с заболеванием не установлена',
    'gencc.class.Supportive': 'Поддерживающая',
    'gencc.class.Animal Model Only': 'Только животная модель',
    'gencc.class.Disputed': 'Оспариваемая',
    'gencc.class.Refuted': 'Опровергнутая',
    'gencc.moi.Autosomal dominant': 'Аутосомно-доминантное',
    'gencc.moi.Autosomal recessive': 'Аутосомно-рецессивное',
    'gencc.moi.Mitochondrial': 'Митохондриальное',
    'gencc.moi.Semidominant': 'Полудоминантное',
    'gencc.moi.X-linked': 'Сцепленное с X-хромосомой',
    'gencc.moi.X-linked recessive': 'X-сцепленное рецессивное',
    'gencc.moi.Digenic inheritance': 'Дигенное наследование',
    'gencc.moi.Unknown': 'Не установлено',
    'gencc.moi.Y-linked inheritance': 'Сцепленное с Y-хромосомой',
    'archive.preview_note': 'Проверьте каждую форму, время забора и материал перед импортом. Пока ничего не записано.',
    'archive.changed': 'Источники или профиль изменились либо границы форм неоднозначны. Повторите предпросмотр; ничего не записано.',
    'archive.preview': 'Просмотреть архив PDF',
    'archive.apply': 'Импортировать проверенные формы',
    'archive.forms': 'Форм: {n}',
    'archive.pages': 'Страницы {pages}',
    'archive.specimen.blood': 'Кровь',
    'archive.specimen.urine': 'Моча',
    'archive.specimen.saliva': 'Слюна',
    'archive.specimen.stool': 'Кал',
    'archive.reason.unreadable_or_derived_page': 'Страница не читается либо содержит сводный отчёт.',
    'archive.reason.conflicting_continuation': 'Заголовки продолжения противоречат друг другу.',
    'archive.reason.incomplete_form': 'Не хватает страниц пронумерованного бланка.',
    'archive.reason.ambiguous_form_boundary': 'Не установлена граница формы, дата забора или материал.',
    'archive.reason.ambiguous_form_header': 'Дата забора или материал в заголовке неоднозначны.',
    'archive.reason.no_text': 'Нет читаемого текста.',
    'archive.reason.archive_requires_pdf': 'Этот предпросмотр принимает только PDF-бланки; выберите отдельную папку архива.',
    'archive.reason.several_draw_dates': 'В бланке несколько дат или времён забора. Разделите его по заборам.',
    'archive.reason.unrecognised_rows': 'Не удалось однозначно определить показатель, результат или единицу измерения. Проверьте строки перед импортом.',
    'archive.reason.no_known_marker': 'Не распознано ни одного поддерживаемого лабораторного результата.',
    'archive.reason.conflicting_observations': 'Два бланка противоречат друг другу для одного измерения.',
    'archive.reason.read_error': 'Не удалось прочитать файл без изменений.',
    'tool.sch_ingest_labs.param.archive_preview': 'Предпросмотр отдельных форм PDF без записи.',
    'tool.sch_ingest_labs.param.approve_archive': 'Применить точный токен проверенного предпросмотра архива.',
    'visit.title': 'Лист на приём',
    'visit.stamp': 'Контейнер {id} · Scholion {version} · подготовлен {date}',
    'visit.scope': 'Выбранные записанные факты, текущие назначения и существующие проверки для обсуждения. Лист не устанавливает диагноз и не назначает лечение.',
    'visit.goals': 'Вопросы и записанные цели',
    'visit.measurements': 'Значения вне записанного коридора или цели',
    'visit.medications': 'Записанные текущие назначения',
    'insight.rx.date_uncertain': '{drug}: даты измерений приблизительные; их положение до начала или во время приёма не установлено.',
    'visit.selection_changed': 'Выбранная тема изменилась. Обновите выбор тем для приёма.',
    'visit.load_failed': 'Не удалось загрузить лист на приём. Повторите попытку или вернитесь к выбору тем.',
    'visit.retry': 'Повторить',
    'visit.reselect': 'Выбрать темы заново',
    'visit.empty': 'В этом разделе нет записей.',
    'visit.held': 'Сравнение недоступно · количество: {n}',
    'visit.historical': 'Исторические измерения, вне текущего периода приёма · количество: {n}',
    'visit.date_unverified': 'Дата измерения не подтверждена; результат не устанавливает актуальное наблюдение.',
    'visit.no_corridor': 'Поддержанный референсный коридор не установлен.',
    'visit.observation_source': 'Источник измерения: {source} · основание даты забора: {date_source}',
    'visit.appendix': 'Справочное приложение — отдельно от личных выводов',
    'visit.appendix_note': 'Справочные знания C–E и статусы чтения показаны отдельно. Функция гена и литературный контекст не устанавливают влияние у этого человека; правила клинических выводов сохранены.',
    'visit.include_reference': 'Добавить справочное приложение',
    'visit.back': 'Вернуться к профилю',
    'visit.sources': 'Источники данных',
    'visit.source_pages': 'Страницы источника: {pages}',
    'visit.lab_record': 'Записанный ряд: {marker}, {date}',
    'visit.reading': 'Чтение: {reading}',
    'visit.date_basis.form': 'заголовок забора на бланке',
    'visit.date_basis.manual': 'введена вручную',
    'visit.date_basis.filename': 'имя файла',
    'visit.date_basis.unrecorded': 'не записано',
    'visit.reference_bounds': 'Записанный коридор',
    'visit.range_note': 'Отметка коридора — сравнение с записанными границами, а не диагноз.',
    'tool.sch_overview.param.visit_sheet': 'true возвращает лист на приём с источниками вместо сводки',
    'tool.sch_overview.param.include_reference': 'добавить отдельное справочное приложение C–E при visit_sheet=true',
    'visit.date_basis.ordered': 'дата заказа или получения; дата забора не установлена',
    'visit.print': 'Напечатать лист на приём',
    'radar.heuristic': 'Радар Scholion — собственная эвристика проекта для навигации по записанным данным, а не валидированный клинический калькулятор риска.',
    'fib4.heading': 'Индекс фиброза печени (FIB-4)',
    'fib4.meaning': 'Расчёт по анализам крови для оценки вероятности выраженного фиброза печени — образования рубцовой ткани. Сам по себе не устанавливает диагноз или стадию фиброза.',
    'fib4.population': 'Первоначально разработан для взрослых с коинфекцией ВИЧ/ВГС; позднее используется в маршрутах оценки взрослых с MASLD. Одних анализов недостаточно для установления применимости такого маршрута.',
    'fib4.endpoint': 'Неинвазивная поддержка оценки фиброза печени; самостоятельно не устанавливает диагноз или стадию фиброза.',
    'fib4.horizon': 'Оценка на момент записанного забора; не вероятность будущего события.',
    'fib4.scope': 'Значение формулы для обсуждения с врачом. Диагностическая категория и клинический порог автоматически не присваиваются. При остром заболевании FIB-4 может быть неприменим; клиническая применимость требует отдельной оценки.',
    'fib4.context_missing': 'Клинический контекст и отсутствие острого заболевания не установлены этими лабораторными входами; клиническая категоризация не дана.',
    'fib4.different_sources': 'Входные значения относятся к разным исходным бланкам; совпадения дат недостаточно для подтверждения одного забора.',
    'fib4.no_draw': 'Для этих входов не найден штамп с установленной датой забора.',
    'fib4.newer_partial': 'Есть более поздний неполный забор ({date}); показанный индекс использует названный здесь последний полный забор.',
    'fib4.invalid_observation': 'Нужно точное, положительное, конечное и однозначное измерение: {marker}.',
    'fib4.unit_unavailable': 'Записанную единицу нельзя подтвердить или пересчитать для показателя «{marker}».',
    'fib4.age_estimated': 'Возраст на дату забора оценён по году рождения; значение формулы сохраняет эту приблизительность.',
    'fib4.too_young': 'До 35 лет диагностическая точность низкая. Scholion не выдаёт этот индекс; врач выбирает другую оценку при наличии показаний.',
    'fib4.older_age': 'После 65 лет для интерпретации нужны возрастные критерии; универсальный порог здесь не применяется.',
    'fib4.future_draw': 'Будущая дата забора не может служить входом для этого расчёта.',
    'fib4.ignored_dates': 'У части измерений указан только месяц, дата имени файла/заказа или неизвестное основание даты; они не объединены в этот забор.',
    'fib4.invalid_age': 'Записанная дата или год рождения некорректны для этого забора.',
    'fib4.invalid_result': 'Эти входы не дают конечного значения формулы.',
    'fib4.status.computed': 'Формула рассчитана; клиническая категоризация не дана',
    'fib4.status.missing': 'Расчёт недоступен: не хватает совместимых входов',
    'fib4.status.invalid': 'Расчёт не дан: некорректные входы',
    'fib4.status.not_applicable': 'Индекс не дан для этой возрастной группы',
    'fib4.short.missing': 'недостаточно данных',
    'fib4.short.invalid': 'не рассчитан',
    'fib4.short.not_applicable': 'не применим',
    'fib4.age': 'Возраст на дату забора: {age} лет',
    'fib4.missing': 'Недостающие входы для этого забора: {items}',
    'fib4.input_age': 'возраст на дату забора',
    'fib4.inputs': 'Входы и даты забора',
    'fib4.formula': 'Формула: {formula}',
    'fib4.input.ast': 'АСТ',
    'fib4.input.alt': 'АЛТ',
    'fib4.input.platelets': 'тромбоциты',
    'prs.recalculate.title': 'Проверить сохранённые PGS после исправления расчёта',
    'prs.recalculate.new_traits': 'В панели доступны модели ещё для {count} признаков. Пересчёт покажет, какие процентильные оценки можно подтвердить по вашим генотипам и референсной группе.',
    'prs.recalculate.note': 'Для {count} признаков не подтверждён расчёт аллелей по исправленным правилам. Прежние перцентили сохранены в истории и исключены из подтверждённых результатов. Обновление приложения само их не пересчитывает.',
    'prs.recalculate.instructions': 'Сначала проверьте закреплённые модели по уже подготовленному VCF позиций моделей с прочитанными референсными гомозиготами. Обращайтесь к BAM только за недостающими чтениями; полная повторная подготовка генома не нужна. Сохраните резервную копию и обновите отчёт PGS; результаты без доступного эталона оставьте неподтверждёнными. Это отдельная локальная операция с геномом, которая не запускается при обновлении.',
    'prs.recalculate.open': 'Как пересчитать',
    'prs.validation.withdrawn': 'Перцентиль не установлен: расчёт, калибровка или координаты не подтверждены.',
    'prs.validation.scoring_unverified': 'Вызванные аллели не удалось рассчитать по проверенным правилам сопоставления.',
    'prs.validation.method_unknown': 'Метод расчёта не сохранён.',
    'prs.validation.method_unsupported': 'Этот запасной метод не устанавливает подтверждённый популяционный перцентиль.',
    'prs.validation.percentile_missing': 'Нет допустимого перцентиля.',
    'prs.validation.model_outcome_mismatch': 'Файл весов {model} не подтверждает проверенный признак.',
    'prs.validation.reference_parameters_missing': 'Не сохранены сырой балл или среднее, SD и z эталона.',
    'prs.validation.calibration_inconsistent': 'Перцентиль не согласуется с сохранённым баллом и эталоном.',
    'prs.validation.reference_identity_missing': 'Неизвестны эталонная панель или популяция.',
    'prs.validation.reference_population_mismatch': 'Популяция эталона не совпадает с сохранённой панелью.',
    'prs.validation.reference_orientation_unverified': 'Балл модели рассчитан. Для сравнения с другими людьми нужна шкала, в которой те же варианты учтены на проверенной цепи генома.',
    'prs.validation.reference_not_checked': 'Пригодность эталона или его сохранённое происхождение не подтверждены.',
    'prs.validation.reference_needs_full_reading': 'Для этой шкалы нужны все позиции модели. Часть позиций не удалось уверенно прочитать, поэтому личный процентиль не рассчитан.',
    'prs.validation.reference_missing_contribution': 'Непрочитанные позиции могут изменить категорию оценки.',
    'prs.validation.reference_missing_range': 'С учётом непрочитанных позиций возможен диапазон {low}–{high}; категория оценки неопределённа.',
    'prs.reference.manifest_counts': 'Прочитано {read}/{total} референсных записей, ориентация цепи исправлена у {flips} строк модели.',
    'prs.reference.manifest_exact': 'Личная сумма и популяционная шкала используют один проверенный манифест.',
    'prs.reference.manifest_range': 'Набор расчётных позиций согласован со шкалой; с учётом непрочитанных позиций возможен диапазон {low}–{high}.',
    'prs.validation.reference_manifest_formula_mismatch': 'Опубликованная шкала не воспроизводит все термы или исходную формулу модели. Для популяционного процентиля нужна совместимая шкала.',
    'prs.validation.reference_manifest_unavailable': 'Не удалось проверить точный опубликованный манифест расчётных позиций. Повторите расчёт при доступности проверенного файла.',
    'prs.validation.reference_manifest_source_mismatch': 'Файл весов отличается от использованного при построении опубликованной шкалы.',
    'prs.validation.reference_manifest_build_mismatch': 'Опубликованный манифест использует координаты GRCh38. Требуется проверенное сопоставление сборок.',
    'prs.validation.reference_sex_ploidy_unverified': 'Чтение половых хромосом не подтверждает число копий, необходимое для применения шкалы.',
    'prs.validation.reference_revision_changed': 'Опубликованная референсная шкала или набор учтённых позиций изменились. Пересчитайте модель по проверенной ревизии шкал.',
    'prs.validation.reference_superseded': 'Новая шкала учитывает все позиции модели. Для сравнения по ней нужен пересчёт с чтением всех этих позиций.',
    'prs.validation.build_unknown': 'Сборка координат генома или модели неизвестна либо не поддерживается.',
    'prs.validation.build_mismatch': 'Сборки координат генома и модели не совпадают.',
}

MESSAGES.update({
    'curation.coverage': 'Функция гена: {function}. Зарегистрированные связи ген–вариант с описанным эффектом: {count}.',
    'curation.function_yes': 'описана',
    'curation.function_no': 'не описана',
    'curation.coverage_notice': 'Здесь учитываются эффекты вариантов с источниками. Незарегистрированная связь не означает отсутствия опубликованного эффекта; близости, участия в исследовании или одной классификации недостаточно.',
    "web.phenotype.title": "\u0424\u0435\u043d\u043e\u0442\u0438\u043f \u0438 \u0434\u0438\u043d\u0430\u043c\u0438\u043a\u0430",
    "web.phenotype.year": "\u041f\u043e\u0441\u043b\u0435\u0434\u043d\u0438\u0439 \u0433\u043e\u0434",
    "web.phenotype.short": "\u041d\u0435\u0434\u043e\u0441\u0442\u0430\u0442\u043e\u0447\u043d\u043e \u0438\u0437\u043c\u0435\u0440\u0435\u043d\u0438\u0439",
    "web.phenotype.recorded": "\u0417\u0430\u043f\u0438\u0441\u0430\u043d\u043d\u043e\u0435 \u0438\u0437\u043c\u0435\u0440\u0435\u043d\u0438\u0435",
    "web.phenotype.lab": "\u041b\u0430\u0431\u043e\u0440\u0430\u0442\u043e\u0440\u043d\u043e\u0435 \u0438\u0437\u043c\u0435\u0440\u0435\u043d\u0438\u0435",
    "web.goal.notes": "\u0421\u043e\u0445\u0440\u0430\u043d\u0451\u043d\u043d\u0430\u044f \u0446\u0435\u043b\u044c \u0438 \u0437\u0430\u043c\u0435\u0442\u043a\u0438",
    "web.goal.settings": "\u0426\u0435\u043b\u0438 \u0438 \u043f\u0440\u0438\u0447\u0438\u043d\u044b \u0438\u0445 \u0432\u044b\u0431\u043e\u0440\u0430",
    "web.focus.details": "\u0421\u043e\u0445\u0440\u0430\u043d\u0451\u043d\u043d\u044b\u0435 \u0437\u0430\u043c\u0435\u0442\u043a\u0438 \u0438 \u0434\u043d\u0435\u0432\u043d\u0438\u043a",
    "web.focus.updated": "\u0418\u0437\u043c\u0435\u0440\u0435\u043d\u0438\u044f \u043e\u0431\u043d\u043e\u0432\u043b\u044f\u044e\u0442\u0441\u044f \u0438\u0437 \u0432\u0430\u0448\u0438\u0445 \u0434\u0430\u043d\u043d\u044b\u0445. \u0417\u0430\u043c\u0435\u0442\u043a\u0438 \u0438 \u043e\u0436\u0438\u0434\u0430\u0435\u043c\u044b\u0435 \u044d\u0444\u0444\u0435\u043a\u0442\u044b \u2014 \u0441\u043e\u0445\u0440\u0430\u043d\u0451\u043d\u043d\u044b\u0439 \u043a\u043e\u043d\u0442\u0435\u043a\u0441\u0442.",
    "web.prs.validation": "\u041f\u0440\u043e\u0432\u0435\u0440\u043a\u0430 \u0440\u0430\u0441\u0447\u0451\u0442\u0430",
    "web.prs.unverified": "\u041f\u0435\u0440\u0446\u0435\u043d\u0442\u0438\u043b\u044c \u0442\u0440\u0435\u0431\u0443\u0435\u0442 \u043f\u0440\u043e\u0432\u0435\u0440\u043a\u0438",
    "web.genome.gene_missing": "\u0413\u0435\u043d \u043d\u0435 \u0443\u043a\u0430\u0437\u0430\u043d \u0432 \u044d\u0442\u043e\u0439 \u0430\u043d\u043d\u043e\u0442\u0430\u0446\u0438\u0438",
    "prs.high_rule": "P80 означает, что балл модели выше, чем примерно у 80 из 100 человек в группе сравнения. Для количественного признака это место на шкале показателя. Для заболевания вероятность в процентах здесь не рассчитывается. В список входят результаты с покрытием не менее 90% позиций и суммы абсолютных весов. При сверке моделей требуется P80 или выше по каждой проверенной модели одного исхода. Неполные результаты ниже показаны отдельно как диагностические.",
    "prs.reading_incomplete": "Неполный расчёт: покрыто {positions}% позиций и {weights}% суммы абсолютных весов; требуется не менее 90% по обоим показателям. В сводку выше среднего не включён.",
    "web.prs.incomplete": "Неполный расчёт",
    "longevity.catalogue_variant": "Изучался в исследованиях долголетия; направление и величина эффекта аллеля не курированы. См. первичные публикации.",
    "longevity.catalogue_note": "LongevityMap (HAGR) — литературный каталог. Эти записи отражают опубликованные ассоциации, а не доказанное влияние у человека. E означает отсутствие курируемой интерпретации этого варианта у Scholion; это не оценка всего гена или публикации.",
    "longevity.count_note": "{count} — число позиций каталога с сохранённым генотипом, включая референсные чтения; это не число генов или благоприятных вариантов.",
    "web.longevity.catalogue": "Ассоциации без курируемого направления эффекта",
    "web.longevity.positions": "{count} позиций",
})

MESSAGES["web.goal.note"] = "\u0417\u043d\u0430\u0447\u0435\u043d\u0438\u044f \u043e\u0431\u043d\u043e\u0432\u043b\u044f\u044e\u0442\u0441\u044f \u0438\u0437 \u0437\u0430\u043f\u0438\u0441\u0430\u043d\u043d\u044b\u0445 \u0438\u0437\u043c\u0435\u0440\u0435\u043d\u0438\u0439. \u0426\u0435\u043b\u0438 \u0438 \u0432\u044b\u0434\u0435\u043b\u0435\u043d\u043d\u044b\u0435 \u043f\u0435\u0440\u0438\u043e\u0434\u044b \u043e\u0442\u043d\u043e\u0441\u044f\u0442\u0441\u044f \u043a \u0432\u0430\u0448\u0435\u0439 \u0441\u043e\u0445\u0440\u0430\u043d\u0451\u043d\u043d\u043e\u0439 \u043b\u0438\u0447\u043d\u043e\u0439 \u0446\u0435\u043b\u0438."

MESSAGES["goal.origin.line"] = "\u041f\u0440\u0438\u0447\u0438\u043d\u0430 \u0432\u044b\u0431\u043e\u0440\u0430 \u0446\u0435\u043b\u0438: {origin} \u00b7 {reason}"
MESSAGES["web.phenotype.derived"] = "\u0420\u0430\u0441\u0447\u0451\u0442 \u043f\u043e \u0442\u0435\u043a\u0443\u0449\u0438\u043c \u0438\u0437\u043c\u0435\u0440\u0435\u043d\u0438\u044f\u043c"

MESSAGES["web.prs.stat_reliable"] = "\u043f\u0440\u043e\u0432\u0435\u0440\u0435\u043d\u043d\u044b\u0435 \u043f\u0435\u0440\u0446\u0435\u043d\u0442\u0438\u043b\u0438"

MESSAGES.update({
    "screen.why.metadata_unverified": "происхождение не подтверждено: метаданные отсутствуют, повреждены или созданы до проверки идентичности входа",
    "screen.why.source_unavailable": "исходный VCF недоступен или не читается",
    "screen.why.source_changed": "входной файл или его идентичность изменились",
    "screen.why.table_changed": "изменились таблица или запись её происхождения",
    "screen.why.sample_changed": "выбранный образец не совпадает с использованным при сканировании",
    "lipidgen.direction_unknown": "Чтение доступно; направление эффекта не курировано"
})

MESSAGES.update({
    "web.longevity.context_h": "Курируемые пояснения к вариантам",
    "web.longevity.health_context": "Связанные показатели и Системы",
    "web.longevity.lipid_genes": "Обмен липидов и триглицериды",
    "web.longevity.triglycerides_missing": "В профиле пока нет результатов анализа на триглицериды.",
    "web.longevity.polygenic": "Полигенная оценка",
    "web.longevity.phenoage": "PhenoAge по анализам",
    "web.longevity.uncurated_h": "Прочитанные позиции без курируемой интерпретации варианта"
})

MESSAGES.update({
    "labs.display_window": "\u0422\u0435\u043a\u0443\u0449\u0438\u0435 \u0440\u0435\u0437\u0443\u043b\u044c\u0442\u0430\u0442\u044b \u2014 \u0437\u0430 \u043f\u043e\u0441\u043b\u0435\u0434\u043d\u0438\u0435 12 \u043c\u0435\u0441\u044f\u0446\u0435\u0432. \u0411\u043e\u043b\u0435\u0435 \u0441\u0442\u0430\u0440\u044b\u0435 \u0438\u0437\u043c\u0435\u0440\u0435\u043d\u0438\u044f \u0441\u043e\u0445\u0440\u0430\u043d\u0435\u043d\u044b \u0432 \u0438\u0441\u0442\u043e\u0440\u0438\u0438 \u0438 \u0433\u0440\u0430\u0444\u0438\u043a\u0430\u0445.",
    "labs.history_available": "\u0411\u043e\u043b\u0435\u0435 \u0441\u0442\u0430\u0440\u044b\u0435 \u0440\u0435\u0437\u0443\u043b\u044c\u0442\u0430\u0442\u044b ({n}) \u0434\u043e\u0441\u0442\u0443\u043f\u043d\u044b \u0447\u0435\u0440\u0435\u0437 scholion labs --history.",
    "labs.history_heading": "\u0418\u0441\u0442\u043e\u0440\u0438\u044f \u2014 \u0440\u0435\u0437\u0443\u043b\u044c\u0442\u0430\u0442\u044b \u0441\u0442\u0430\u0440\u0448\u0435 \u0433\u043e\u0434\u0430 ({n})",
    "labs.history_note": "\u041e\u0442\u043a\u043b\u043e\u043d\u0435\u043d\u0438\u044f \u0432 \u0438\u0441\u0442\u043e\u0440\u0438\u0438 \u043e\u0442\u043d\u043e\u0441\u044f\u0442\u0441\u044f \u043a \u0434\u0430\u0442\u0435 \u0438\u0437\u043c\u0435\u0440\u0435\u043d\u0438\u044f, \u0430 \u043d\u0435 \u043a \u0442\u0435\u043a\u0443\u0449\u0435\u043c\u0443 \u0441\u043e\u0441\u0442\u043e\u044f\u043d\u0438\u044e.",
    "labs.historical": "\u0418\u0441\u0442\u043e\u0440\u0438\u0447\u0435\u0441\u043a\u043e\u0435 \u0438\u0437\u043c\u0435\u0440\u0435\u043d\u0438\u0435 \u2014 \u0441\u0442\u0430\u0440\u0448\u0435 \u0433\u043e\u0434\u0430.",
    "labs.date_unknown": "\u0414\u0430\u0442\u0430 \u0438\u0437\u043c\u0435\u0440\u0435\u043d\u0438\u044f \u043d\u0435\u0438\u0437\u0432\u0435\u0441\u0442\u043d\u0430; \u0430\u043a\u0442\u0443\u0430\u043b\u044c\u043d\u043e\u0441\u0442\u044c \u043d\u0435 \u0443\u0441\u0442\u0430\u043d\u043e\u0432\u043b\u0435\u043d\u0430.",
    "target.historical": "\u0418\u0441\u0442\u043e\u0440\u0438\u0447\u0435\u0441\u043a\u043e\u0435 \u0437\u043d\u0430\u0447\u0435\u043d\u0438\u0435: {value} ({date}); \u0441 \u0442\u0435\u043a\u0443\u0449\u0435\u0439 \u0446\u0435\u043b\u044c\u044e \u043d\u0435 \u0441\u0440\u0430\u0432\u043d\u0438\u0432\u0430\u0435\u0442\u0441\u044f.",
    "prs.validation.calibration_only": "\u0427\u0442\u0435\u043d\u0438\u0435 \u0433\u0435\u043d\u043e\u043c\u0430 \u0438 \u0441\u0431\u043e\u0440\u043a\u0438 \u043a\u043e\u043e\u0440\u0434\u0438\u043d\u0430\u0442 \u043f\u0440\u043e\u0432\u0435\u0440\u0435\u043d\u044b. \u041f\u0435\u0440\u0446\u0435\u043d\u0442\u0438\u043b\u044c \u043d\u0435\u0434\u043e\u0441\u0442\u0443\u043f\u0435\u043d: \u044d\u0442\u0430\u043b\u043e\u043d\u043d\u0430\u044f \u043a\u0430\u043b\u0438\u0431\u0440\u043e\u0432\u043a\u0430 \u043d\u0435 \u043f\u043e\u0434\u0442\u0432\u0435\u0440\u0436\u0434\u0435\u043d\u0430."
})

MESSAGES['prs.independent_reference'] = 'Приблизительный перцентиль по независимо проверенному эталону: {count} образца {population}, среднее и стандартное отклонение. Проверена шкала балла, а не клиническая точность или абсолютный риск болезни.'
MESSAGES['prs.verified_definition'] = 'У проверенного перцентиля подтверждены расчёт, координаты, покрытие и популяционная калибровка. Точность модели оценивается отдельно; перцентиль не является вероятностью болезни.'
MESSAGES['prs.reliable'] = '{reliable}/{total} проверенных перцентилей'
MESSAGES['system.polygenic.reliable'] = 'проверенный перцентиль'

MESSAGES['sources.manual.pgs_reference'] = 'Для эталона нужны полные чтения позиций, проверка направления аллелей и совпадение исходной и гармонизированной модели; обычное обновление каталога этого не подтверждает.'
MESSAGES['web.prs.details'] = 'Расчёт и точность модели'
MESSAGES['web.prs.coverage'] = 'Прочитано позиций: {positions}%; учтено весов: {weights}%.'
MESSAGES['web.prs.accuracy_missing'] = 'Предсказательная точность этой модели не записана.'
MESSAGES['web.prs.accuracy_note'] = 'AUROC характеризует различение групп в исследовании, а не вашу вероятность болезни.'

MESSAGES.update({'web.second.gen_absent': 'Аллель справочника не выявлен в прочитанной позиции (речь о варианте, а не об отсутствии гена): {genes}', 'system.panel.conclusion_absent': 'аллель справочника не выявлен в прочитанных позициях: {genes}', 'web.life.monthly_mean': 'Среднее устройства за месяц', 'web.life.dated_readings': 'Измерения с датой', 'web.prs.incomplete': 'Недостаточно прочитанных генотипов', 'prs.reading_incomplete': 'Недостаточно прочитанных генотипов: {positions}% позиций и {weights}% абсолютной массы весов; для обоих требуется 90%. В сводку выше среднего не включено.', 'prs.reading_sources': 'Балл считается по прочитанным генотипам в переданном VCF, в том числе подготовленном из BAM. VCF только с вариантами может не содержать референсные гомозиготы; отсутствие строки не считается референсом. Если есть только VCF, нужен VCF позиций модели с прочитанными референсными генотипами из источника, в котором эти генотипы сохранены. Без этих чтений перцентиль остаётся неподтверждённым. При наличии BAM из него можно получить недостающие чтения.'})


MESSAGES.update({
    'prs.recompute.no_input': 'Сохранённый отчёт PGS доступен, но на этой машине нет доступного VCF позиций моделей или подключённого VCF генома. Подключите локальный исходник: из перенесённого отчёта генотипы восстановить нельзя. BAM с подходящим референсом позволяет дочитать недостающие позиции.',
    'prs.recompute.build_unknown': 'Сборка координат исходника не подтверждена. Подключите VCF с записанной сборкой GRCh37 или GRCh38.',
    'prs.recompute.population_unknown': 'Референсная популяция не определена. Подготовьте подключённый геном или укажите референсную популяцию до пересчёта.',
    'prs.recompute.sample_mismatch': 'Исходник должен содержать один образец, совпадающий с подключённым геномом и определением популяции. Результаты не заменены.',
    'prs.recompute.invalid_vcf': 'Локальный VCF не удалось прочитать. Проверьте путь и файл с одним образцом.',
    'prs.recompute.no_models': 'Для этих признаков нет закреплённых моделей.',
    'prs.recompute.no_uvx': 'Для отдельного исполнителя PGS нужен uvx; установите uv до запуска.',
    'prs.recompute.ready': 'Пересчитать закреплённые модели PGS по локальным вызванным генотипам. Переиспользовать существующий VCF, при наличии подходящего BAM дочитать недостающие позиции. Исходный отчёт сохраняется до проверки полностью рассчитанной замены.',
    'prs.recompute.build_mismatch': 'VCF, BAM, координаты модели и референсная FASTA должны использовать одну подтверждённую сборку.',
    'prs.recompute.download': 'Загрузка модели {id} · получено {mb} МБ',
    'prs.recompute.index': 'Подготовка данных генома. Обработано записей — {count}',
    'prs.recompute.scan': 'Проверка позиций модели {id}',
    'prs.recompute.model': 'Подготовка модели {id}',
    'prs.recompute.model_missing': 'Модели {id} нет в кеше; без сети её нельзя загрузить для пересчёта.',
    'prs.recompute.chromosome': 'Дочитывание позиций моделей на хромосоме {chrom}',
    'prs.recompute.written': 'Новый отчёт PGS проверен и сохранён. Перцентили без проверенной калибровки остаются неподтверждёнными.',
    'prs.recompute.stopped': 'Пересчёт остановлен. Предыдущий отчёт PGS не заменён.',
    'prs.recompute.failed': 'Пересчёт не завершён. Предыдущий отчёт PGS не заменён.',
    'gene.reading.no_records': 'На участке нет записей VCF.',
    'gene.reading.no_valid_calls': 'В VCF есть записи ({count}), но в них нет надёжного генотипа.',
    'gene.reading.bam_depth': 'По BAM: ≥1× на {pct1}% оснований гена, ≥20× на {pct20}%.',
    'genome.reference_presumed': 'Предположительно референсная',
    'genome.reference_presumed_note': 'В полногеномном VCF нет строки для этой позиции. Без BAM генотип остаётся предположением.',
    'genome.bam_check.called': 'Генотип определён по BAM',
    'genome.bam_check.refused': 'В VCF нет строки. Проверка по BAM не подтвердила генотип: {reason}.',
    'genome.bam_check.no_vcf': 'исходный VCF недоступен',
    'genome.bam_check.no_bam': 'выравнивание недоступно',
    'genome.bam_check.no_index': 'нет индекса BAM',
    'genome.bam_check.no_reference': 'нет подходящего референсного FASTA',
    'genome.bam_check.no_bcftools': 'не найден bcftools',
    'genome.bam_check.unsupported_locus': 'адресный вызов поддерживает двухаллельные SNP на аутосомах',
    'genome.bam_check.sample_mismatch': 'образцы в BAM и VCF не совпадают',
    'genome.refused_head.build_mismatch': 'сборки источников генома не совпадают',
    'genome.bam_check.build_mismatch': 'сборки BAM, FASTA и VCF не подтверждены как совпадающие',
    'genome.bam_check.reference_mismatch': 'референс или хромосома не совпадают с позицией',
    'genome.bam_check.no_call': 'не получен сопоставимый генотип',
    'genome.bam_check.low_quality': 'недостаточная глубина или качество вызова',
    'genome.bam_check.read_failed': 'не удалось прочитать исходные данные',
    'gene.reading.not_checked': 'Область не проверена по доступному исходнику.',
    'gene.reading.variants': 'Отличий, записанных в доступном VCF: {count}.',
    'gene.reading.no_differences': 'В доступных записях проверенной области отличий от эталонной последовательности {assembly} не выявлено.',
    'gene.reading.no_coverage': 'В выбранной области нет прочтений; отсутствие вариантов в VCF не позволяет её оценить.',
    'gene.reading.coverage_unknown': 'Покрытие не измерено. Отсутствующие строки VCF не подтверждают референсные генотипы.',
    'gene.reading.partial_coverage': 'Непокрытые позиции не оценены. Покрытие прочтениями не является долей подтверждённых референсных генотипов.',
    'gene.reading.covered': 'Область покрыта прочтениями; сама глубина не подтверждает референсные генотипы в каждой позиции.',
    'gene.reference_link': 'Эталонная последовательность проверенной области',
    'gene.coverage_build_unknown': 'Сборка выравнивания не подтверждена относительно проверяемой области.',
})

MESSAGES["gene.coverage_line"] = "{what}: прочтения на {pct1}% позиций (≥1×), {pct0}% без прочтений; в среднем {mean}×, минимум {min}×; ≥10× на {pct10}%, ≥20× на {pct20}%."
MESSAGES["prs.recalculate.instructions"] = "План: scholion prs --recalculate; подтверждение: scholion prs --recalculate --yes. Панель обновления в вебе и sch_recompute запускают ту же операцию установленного пакета. Прогресс и остановка: scholion recompute --status или --stop. Исходники остаются локальными; сбой или остановка сохраняет прежний отчёт."

MESSAGES["tool.sch_recompute.param.stop"] = 'Попросить остановку текущего локального пересчёта; новая операция не запускается.'

MESSAGES["prs.server_timeout"] = 'Локальный исполнитель не ответил за отведённое время.'

MESSAGES["gene.reference_calls"] = 'Прочитанные референсные генотипы (качество оценивается по каждой позиции)'

MESSAGES["recompute.worker_failed"] = 'Пересчёт PGS не удалось запустить: {error}. Прежний отчёт сохранён.'

MESSAGES.update({'prs.saved.label': 'Старое значение: {value} (неподтверждённое)', 'prs.saved.recalculate': 'Пересчитайте PGS перед использованием результата. Старое значение останется видимым до успешного сохранения нового отчёта.', 'prs.saved.unverified': 'Пересчёт может проверить результат; для подтверждённого перцентиля также нужен подходящий эталон. Это значение исключено из подтверждённых результатов.'})

MESSAGES["prs.saved.short"] = 'Старое · не подтверждено'

MESSAGES.update({'insight.reference': 'Референс: {low}–{high}', 'insight.database': 'ClinVar: {classification} · {review} · {accession} · проверено {date}', 'insight.database.Pathogenic': 'Патогенный', 'insight.database.Benign': 'Доброкачественный', 'insight.database.Conflicting classifications of pathogenicity': 'Противоречивые классификации', 'insight.database.no_assertion_criteria_provided': 'Критерии оценки не представлены', 'insight.database.criteria_provided_single_submitter': 'Критерии представлены, один заявитель', 'insight.database.criteria_provided_multiple_submitters_no_conflicts': 'Критерии представлены несколькими заявителями, без противоречий', 'insight.database.criteria_provided_conflicting_classifications': 'Критерии представлены, классификации противоречивы'})

MESSAGES.update({'insight.no_changes': 'С сохранённого разбора изменений нет.', 'insight.unchanged': 'Без изменений'})

MESSAGES.update({'insight.target': 'Записанная цель: {value} {unit}'})

MESSAGES["web.phenotype.device_history"] = 'История устройства: {source}'

MESSAGES.update({"doc.clinician_brief": '# Scholion — информация для врача\n\nScholion объединяет историю анализов, записанные назначения, геном и измерения носимых устройств в одном локальном профиле. Помогает подготовиться к приёму; не устанавливает диагноз и не назначает лечение.\n\n## Начните с листа на приём\n\nОткройте **Лист на приём** на вкладке «Сегодня» и выберите Системы, тематические генетические панели и вопрос визита. Короткая справка начинается со значимых находок и датированных измерений, включая доступную годовую динамику. Генетика отбирается по явной связи с обсуждаемым анализом или назначением; рядом с каждым фактором указано, почему он включён. Это не алфавитная выборка каталога. Важные записанные предупреждения сохраняются и при узком выборе темы. Полная справка и источники остаются доступны; завершённые курсы остаются в истории лечения. Подготовка справки не запускает пересчёт генома или полигенных оценок.\n\n## Учитывайте масштаб изменений\n\n**Год** показывает долгосрочное направление, **квартал и месяц** — формирующиеся изменения при наличии сопоставимых измерений. Недавнее снижение может сочетаться с ростом на более длинном интервале. Рядом с наблюдениями указаны даты, единицы и источники. Вес и ИМТ объединяют записанные измерения и данные Garmin в одну хронологию; у каждой точки сохраняются источник и период усреднения.\n\nИзменения симптомов, повседневной активности и переносимости со слов человека показаны отдельно от измеренной динамики. Улучшение после записанного начала назначения устанавливает последовательность событий, но не доказывает действие лечения. Генетика и известные сведения об образе жизни дополняют картину, не заменяя обследование.\n\n## Как читать генетические данные\n\nКарточка гена начинается с известной функции, затем показывает фактическое чтение и качество, известное влияние конкретного варианта и применимые сопоставления с измерениями человека. Нажатие на букву **Scholion A–E** открывает определение уровня, на ген — подробности и источники. Достоверность связи «ген–заболевание» **GenCC** и классификация варианта **ClinVar** имеют отдельные обозначения и источники. Отсутствие чтения не означает отсутствия гена или аллеля.\n\nВ находке указаны зиготность и наследование с источником. Одиночная гетерозиготная находка при подтверждённой рецессивной модели — контекст носительства, а не диагноз. Доминантные, X-сцепленные, смешанные и неопределённые случаи сохраняют свои пояснения. Два гетерозиготных варианта не устанавливают компаунд-гетерозиготность без известной фазы. Классификация варианта, достоверность связи гена с заболеванием и смысл находки для человека — разные вопросы.\n\nСуществующие Системы сохранены. Для метилирования есть общая тематическая группа; исследовательские ассоциации нейромедиаторов и стресса отделены от клинической нейрогенетики. Связь с редким метаболическим заболеванием поясняется на карточке гена, без новой оценки Системы.\n\n**Перцентиль PGS — положение в эталонной популяции, а не вероятность болезни.** Требуется проверка расчёта, покрытия, координат и калибровки. Ранее сохранённые неподтверждённые значения сохраняют свой статус и пояснение. Клиническим выводам нужны собственные основания; одной ассоциации из каталога недостаточно для диагноза.\n\n## Используйте наблюдения, решение оставляйте клиническим\n\nОдного свежего измерения в записанном диапазоне может быть достаточно, чтобы описать текущее состояние показателя. Нехватка точек для тренда сама по себе не требует новых анализов. Дополнительное обследование должно иметь конкретное показание или следовать существующему плану контроля. Цели, лечебные решения и последующее наблюдение определяет лечащий врач.\n\nОдни и те же рассчитанные факты доступны в локальном приложении, CLI и MCP. Языковой ассистент получает эти факты и их происхождение; его формулировки также требуют клинической оценки. Профиль остаётся локальным, пока человек не выберет внешнего ассистента или другую явную передачу данных.\n\n**Обратная связь:** scholion.dev@proton.me · [Проект и документация](https://github.com/CrossRead/scholion). Не отправляйте данные пациентов в открытые обсуждения или незапрошенные вложения. [Расширенное описание проекта — на английском](for-clinicians-details).\n'})

MESSAGES["web.measurement.month_only"] = 'Записанное значение; известен месяц'

MESSAGES.update({
    'genlab.title': 'Генетика и результаты анализов',
    'genlab.facts': 'Записанные факты',
    'genlab.interpretation': 'Интерпретация',
    'genlab.hypothesis': 'Гипотеза для проверки',
    'genlab.details': 'Основания, качество и применимость',
    'genlab.lab_source': 'Источник анализа',
    'genlab.genotype_source': 'Источник генотипа',
    'genlab.checked': 'Источник знания проверен: {date}; это не клиническая валидация.',
    'genlab.contrary': 'Наблюдения в противоположном направлении',
    'genlab.check_quality': 'До интерпретации сочетания проверьте имеющийся отчёт, локус и качество вызова. Это не автоматическая рекомендация нового исследования.',
    'genlab.check_context': 'Проверьте условия забора, лечение и клинический контекст по имеющимся записям. Недостаток точек для тренда сам по себе не обосновывает новые анализы.',
    'genlab.question': 'Добавляет ли подтверждённая источником связь {gene} значимый контекст к показателю «{marker}» при пересмотре действующего плана наблюдения?',
    'genlab.normal_note': 'Значение в диапазоне нормы не отменяет генетическую предрасположенность.',
    'genlab.no_cause': 'Совпадение не устанавливает причину или эффект лечения.',
    'genlab.other_systems': 'Также относится к системам',
    'genlab.quality.usable': 'Вызов пригоден по записанным проверкам качества',
    'genlab.quality.unread': 'Позиция не прочитана; отсутствие аллеля не установлено',
    'genlab.quality.presumed': 'Референсный генотип предположен, а не измерен',
    'genlab.quality.confirmation': 'Вызов содержит основания для подтверждения',
    'genlab.quality.low_depth': 'Недостаточная глубина чтения',
    'genlab.quality.filtered': 'Вызов не прошёл фильтрацию',
    'genlab.quality.imputed': 'Генотип восстановлен статистически',
    'genlab.quality.locus': 'Идентичность локуса не подтверждена',
    'genlab.quality.quality_unknown': 'Качество вызова записано недостаточно',
    'genlab.quality.missing': 'Измерения нет в профиле',
    'genlab.quality.stale': 'Историческое измерение, старше года',
    'genlab.quality.date_unknown': 'Дата измерения отсутствует, некорректна или находится в будущем',
    'genlab.quality.date_uncertain': 'Дата измерения требует подтверждения',
    'genlab.quality.proposed': 'Распознавание показателя ожидает подтверждения',
    'genlab.quality.unit_conflict': 'Единицы измерений не согласованы',
    'genlab.quality.not_comparable': 'Значение или референсный диапазон не позволяют сопоставить направление',
    'genlab.quality.allele_absent': 'В прочитанной позиции не обнаружен аллель каталога',
    'genlab.quality.genotype_scope': 'Этот генотип вне подтверждённой области применимости связи',
    'genlab.quality.sex_scope': 'Пол в исследовании не совпадает или не указан в профиле',
    'genlab.quality.fasting_unknown': 'Забор натощак не подтверждён',
    'genlab.status.concordant': 'Направление связи согласуется с измерением',
    'genlab.status.within': 'Измерение в пределах нормы',
    'genlab.status.different_direction': 'Направления различаются',
    'genlab.status.not_comparable': 'Текущее направление не сопоставляется',
    'genlab.status.context_only': 'Справочный контекст; индивидуальная связь не установлена',
    'genlab.status.hypothesis': 'Гипотеза, не установленная индивидуальная связь',
    'genlab.status.excluded': 'Не подтверждено для этого сопоставления',
    'genlab.status.unread': 'Позиция не прочитана',
    'genlab.status.allele_absent': 'Аллель каталога не обнаружен в прочитанной позиции',
    'genlab.type.common_variant': 'Популяционная связь распространённого варианта',
    'genlab.type.monogenic': 'Контекст моногенного варианта; важно наследование',
    'genlab.type.biomarker_bias': 'Возможное смещение лабораторного показателя',
    'genlab.type.polygenic': 'Полигенная позиция в популяции, не вероятность болезни',
})

MESSAGES["insight.context.different_direction"] = 'Для {gene} {rsid} (Scholion {level}) показатель «{marker}»: {value} {unit} от {date} имеет направление, противоположное записанной связи. Это не исключает генетический вклад: другие факторы могут преобладать.'

MESSAGES["genlab.source"] = 'Источник'

MESSAGES["genlab.reference"] = "Справочная связь"

MESSAGES["genlab.quality.catalogue_identity"] = "Аллель или координаты каталога отличаются от проверенной связи"

MESSAGES["genlab.quality.evidence_scope"] = "Уровень доказательности или тип связи не позволяет автоматическое сопоставление"

MESSAGES["genlab.quality.specimen_unknown"] = "Биоматериал этого результата не указан"

MESSAGES["genlab.quality.specimen_scope"] = "Биоматериал не соответствует изученной связи"

MESSAGES["genlab.quality.unit_scope"] = "Единицы измерения не соответствуют изученному показателю"

MESSAGES["genlab.quality.method_scope"] = "Записанный метод не соответствует изученному показателю"

MESSAGES["genlab.specimen"] = "Биоматериал"

MESSAGES["genlab.specimen.plasma"] = "Плазма"

MESSAGES["genlab.specimen.serum"] = "Сыворотка"

MESSAGES["genlab.specimen.whole_blood"] = "Цельная кровь"

MESSAGES["genlab.specimen.urine"] = "Моча"

MESSAGES["genlab.specimen.blood"] = "Кровь, тип не уточнён"

MESSAGES["genlab.specimen.unknown"] = "Не указан"

MESSAGES["genlab.quality.assembly_unknown"] = "Сборка координат прочитанного результата не подтверждена"

MESSAGES['genlab.status.context_available'] = 'Доступно сочетание наблюдений'
MESSAGES['genlab.status.compatible_pattern'] = 'Совместимый биохимический профиль'
MESSAGES['genlab.status.bias_possible'] = 'Возможное смещение показателя'
MESSAGES['genlab.quality.draw_identity'] = 'Общий забор для этих результатов не подтверждён'
MESSAGES['genlab.quality.diplotype_unconfirmed'] = 'Необходимый полный диплотип не подтверждён'
MESSAGES['genlab.quality.diplotype_context_only'] = 'Этот диплотип не устанавливает рассматриваемое направленное сопоставление'
MESSAGES['genlab.quality.assay_curation_pending'] = 'Для этой связи требуется уточнение применимости метода'
MESSAGES['genlab.quality.episode_and_variant_review'] = 'Сопоставление зависит от клинического эпизода и классификации точного варианта'
MESSAGES['genlab.quality.inheritance_and_phenotype'] = 'Наследование и соответствующий клинический фенотип оцениваются отдельно'
MESSAGES['genlab.quality.molecular_and_biochemical_context'] = 'Механизм гена не устанавливает причинность варианта; важны наследование, фаза и биохимический контекст'
MESSAGES['genlab.quality.clinical_context_required'] = 'Сопоставлять с записанными симптомами, анамнезом и альтернативными объяснениями'
MESSAGES['genlab.quality.diplotype_and_treatment_context'] = 'Для персональной интерпретации нужны полный фармакогенетический фенотип и действующий курс лечения'
MESSAGES['genlab.quality.treatment_not_causal'] = 'Изменения во время лечения сами по себе не доказывают его эффект'
MESSAGES['genlab.specimen.edta_plasma'] = 'Плазма с ЭДТА'
MESSAGES['genlab.specimen.packed_red_blood_cells'] = 'Эритроцитарная фракция'
MESSAGES['genlab.observed_ratio'] = 'Измеренное соотношение, без диагностического референса'
MESSAGES['genlab.reference_patterns'] = 'Механизмы для сопоставления'
MESSAGES['genlab.mechanism_level'] = 'Достоверность механизма, не классификация личного варианта'

MESSAGES['system.meds.relation.class_context'] = 'Связь по классу назначения'
MESSAGES['system.meds.relation.possible_effect'] = 'Возможное влияние; отклик не установлен'
MESSAGES['system.meds.relation.monitoring'] = 'Контекст контроля; не показание к назначению'

MESSAGES['web.labs.other_system'] = 'Прочие показатели'
MESSAGES['web.labs.group_counts'] = 'Измерено: {measured} · Отклонений: {abnormal}'
MESSAGES['web.labs.open_system'] = 'Открыть эту систему в Анализах'

MESSAGES['web.visit.before'] = 'Ранее'
MESSAGES['web.visit.latest'] = 'Сейчас'
MESSAGES['web.visit.observation_appendix'] = 'Исходные измерения — дополнительное приложение'

MESSAGES["web.gen.evidence_link"] = "Доказательства · доверие Scholion"

MESSAGES["genome.other_observation"] = 'Прочитано на этой координате: {genotypes}. Это чтение не подтверждает запрошенный вариант или его влияние.'

MESSAGES['genome.acmg_stale.source_verification_needed'] = 'Расположение источника изменилось; требуется проверить сохранённую идентичность содержимого.'

MESSAGES['genome.acmg_stale.clinvar_verification_needed'] = 'Локальный источник ClinVar изменился; перед использованием отчёта требуется проверить его содержимое.'

MESSAGES['genome.acmg_stale.knowledge_changed'] = 'Справочные знания или правила анализа изменились; требуется обновить анализ.'

MESSAGES['acmg.verify.refused'] = 'Сохранённый отчёт оставлен без изменений. Проверка не подтвердила его: {reason}'

MESSAGES['acmg.verify.done'] = 'Сохранённое содержимое проверено. Расположение источника обновлено без повторного клинического сканирования.'

MESSAGES['recompute.why.acmg_verify'] = 'Проверить содержимое источников ACMG после изменения расположения.'

MESSAGES['acmg.saved_history'] = 'Сохранённые находки — неподтверждённая история, не актуальные клинические выводы'

MESSAGES['acmg.saved_action'] = 'Доступная операция: {command}. Просмотрите план и подтвердите в разделе обновления данных.'

MESSAGES['acmg.source_versions'] = 'ClinVar: {clinvar}; каталог: {catalogue}; анализ: {date}. Последняя внешняя версия источника не проверялась. Правила: {rules}.'

MESSAGES['genome.refused_head.conflicting_calls'] = 'противоречащие друг другу генотипы этого варианта'

MESSAGES['genome.conflicting_calls'] = 'Несколько строк одного варианта содержат несовместимые генотипы. Чтения сохранены, но персональное влияние не определяется. Перед интерпретацией нужно проверить набор вариантов и разрешить противоречие.'

MESSAGES['body.kind.reported_weight'] = 'Записанный вес'

MESSAGES['body.kind.derived_index'] = 'Расчётный индекс'

MESSAGES['body.kind.manufacturer_estimate'] = 'Оценка устройства'

MESSAGES['body.synthetic'] = 'Синтетический пример'

MESSAGES['body.percentage_points'] = 'п.п.'

MESSAGES['body.estimate_notice'] = 'Оценка устройства; изменение само по себе не доказывает рост/потерю тканей или обезвоживание.'

MESSAGES['body.overlap'] = 'Оценки состава тела перекрываются: воду, мышцы и костный показатель нельзя складывать с жиром как отдельные доли веса.'

MESSAGES['body.overlap_example'] = 'Например, вес 60 кг, жир 24,3%, вода 54,4% и оценка мышц 25,1 кг не противоречат друг другу: вода содержится в мышцах и других тканях. Процент жира относится ко всему весу. Массу жира можно рассчитать только по весу и доле жира одного взвешивания. Костный показатель — оценка производителя, а не плотность кости по DXA.'

MESSAGES['body.goal_reached'] = 'Записанная цель достигнута'

MESSAGES['body.goal_above'] = 'Выше записанной цели'

MESSAGES['body.goal_below'] = 'Ниже записанной цели'

MESSAGES['body.legacy'] = 'Сохранённая месячная оценка; записи отдельных взвешиваний и сведения о методике недоступны.'

MESSAGES['body.invalid'] = 'Некоторые сохранённые значения непригодны для расчётов. Исходные значения и причины сохранены в подробностях.'

MESSAGES['body.invalid_h'] = 'Исходные значения для проверки'

MESSAGES['body.garmin_muscle'] = 'Скелетные мышцы (оценка)'

MESSAGES['body.change'] = 'Записанное изменение: {delta} {unit} ({start}–{end})'

MESSAGES['body.monthly'] = 'Среднее за месяц'

MESSAGES['body.last_reading'] = 'Последняя записанная точка'

MESSAGES["body.legacy_partial"] = 'Часть истории сохранена как месячные средние без записей отдельных взвешиваний.'

MESSAGES['body.toward_goal'] = 'Движение к записанной цели'

MESSAGES['body.away_goal'] = 'Движение от записанной цели'

MESSAGES['insight.limit.body_estimate_accuracy_unknown'] = 'Повторяемость не подтверждает точность оценки состава тела или клиническое изменение тканей.'

MESSAGES['folder.native_unavailable'] = 'Системный диалог здесь недоступен. Вставьте путь к папке в поле ниже.'

MESSAGES['folder.dialog_timeout'] = 'Диалог выбора папки не ответил. Можно ввести путь вручную.'

MESSAGES['folder.access_failed'] = 'Папка недоступна или настройку не удалось сохранить. Прежний выбор сохранён.'

MESSAGES['folder.title'] = 'Выбор папки источника'

MESSAGES['folder.path_label'] = 'Полный путь к папке'

MESSAGES['folder.path_placeholder'] = 'C:\\Users\\…\\Documents\\Анализы или /Users/…/Анализы'

MESSAGES['folder.server_path'] = 'Укажите папку на компьютере, где запущен Scholion. Файлы остаются на нём; эта форма их не загружает.'

MESSAGES['folder.native_btn'] = 'Выбрать на компьютере'

MESSAGES['folder.save_hint'] = 'Выберите папку или вставьте её путь, затем сохраните. Импорт запускается отдельно.'

MESSAGES['folder.cancel'] = 'Отмена'

MESSAGES['folder.save'] = 'Сохранить папку'

MESSAGES['folder.prepare_genome'] = 'Подготовить выбранный геном'

MESSAGES['folder.genome_hint'] = 'Выбор папки не запускает анализ. Подготовка проверяет выбранный файл и определяет популяцию при наличии необходимых данных.'

MESSAGES["folder.context_changed"] = 'Выбранный профиль изменился. Закройте форму и откройте выбор папки заново для нужного человека.'

MESSAGES["folder.path_timeout"] = 'Папка не ответила вовремя. Прежний выбор сохранён. Проверьте сетевую папку или выберите другую.'
MESSAGES["folder.saving"] = 'Проверяем папку и сохраняем настройку…'

MESSAGES['acmg.standard.label'] = 'Стандарт вторичных находок'
MESSAGES['acmg.standard.apply'] = 'Применить стандарт'
MESSAGES['acmg.standard.changed'] = 'Стандарт изменён. Проверьте результаты сканирования и покрытие выбранного стандарта.'
MESSAGES['acmg.standard.same'] = 'Этот стандарт уже выбран.'
MESSAGES['acmg.standard.invalid'] = 'Неизвестный стандарт вторичных находок.'
MESSAGES['acmg.standard.confirm'] = 'Подтвердите выбор стандарта.'
MESSAGES['acmg.web_title'] = 'Вторичные находки'
MESSAGES['acmg.web_recorded'] = 'Образец: {sample}. Сборка генома: {assembly}.'
MESSAGES['acmg.web_other'] = 'Носительство и наблюдения для проверки'
MESSAGES['acmg.web_load'] = 'Показать результаты проверки'
MESSAGES['acmg.web_apply_error'] = 'Не удалось применить стандарт. Попробуйте ещё раз.'
MESSAGES['acmg.web_load_error'] = 'Не удалось загрузить результаты. Попробуйте ещё раз.'
MESSAGES['acmg.web_recompute_note'] = 'Откройте пересчёт, чтобы получить актуальный результат.'
MESSAGES['acmg.web_unavailable'] = 'Пока не удалось подтвердить результат проверки.'
MESSAGES['acmg.web_pending'] = 'По выбранному стандарту проверка ещё не выполнена.'
MESSAGES['acmg.web_details'] = 'Сведения об анализе и источниках'
MESSAGES['acmg.web_no_reportable'] = 'Вариантов, требующих врачебного внимания по выбранному стандарту, не выявлено.'
MESSAGES['acmg.web_reportable'] = 'Находок для обсуждения с врачом-генетиком: {n}'
MESSAGES['acmg.web_gene_count'] = 'генов: {n}'
MESSAGES['acmg.web_intro'] = 'Проверка генов, связанных с наследственными заболеваниями, по выбранному медицинскому стандарту.'
MESSAGES['web.clinvar.results'] = 'Результаты ClinVar'

# Embedded Scholion start screen in Ouroboros.
MESSAGES.update({
    'hub.intro': 'Ваши данные о здоровье — в единой картине. Начните с анализов; генетику и данные устройств можно добавить позже.',
    'hub.privacy': 'Файлы обрабатываются на этом компьютере. Результаты, которые вы обсуждаете с ассистентом, передаются согласно настройкам его модели и провайдера.',
    'hub.first': 'С чего начнём?',
    'hub.create': 'Создать мой профиль',
    'hub.existing': 'Я уже пользуюсь Scholion',
    'hub.connect_help': 'Выберите существующую папку данных Scholion или папку profile. Перед подключением мы покажем найденный профиль; файлы останутся на своих местах.',
    'hub.choose': 'Выбрать папку',
    'hub.folder_path': 'Или вставьте полный путь к папке',
    'hub.check_folder': 'Проверить папку',
    'hub.found': 'Профиль найден. Подключить его к панели и ассистенту?',
    'hub.connect': 'Подключить этот профиль',
    'hub.open': 'Открыть Scholion',
    'hub.add_labs': 'Добавить анализы',
    'hub.ready': 'Ваш профиль готов',
    'hub.markers': 'лабораторных показателей',
    'hub.settings': 'Настройки и папки данных',
    'hub.same_profile': 'Эта панель и ассистент работают с одним профилем.',
    'hub.caveat': 'Не медицинское изделие. Второе мнение для обсуждения с врачом.',
    'hub.working': 'Выполняется…',
    'hub.close': 'Закрыть',
    'hub.confirm': 'Подтвердить',
    'hub.unavailable': 'Локальная панель недоступна. Откройте виджет заново или проверьте, включён ли плагин Scholion.',
    'hub.external_link': 'Скопируйте ссылку на источник и откройте её в браузере. Ouroboros ограничивает возможности встроенных панелей.',
    'hub.data_dir': 'Папка данных',
    'hub.profile_dir': 'Структурированный профиль',
    'hub.labs_dir': 'Исходные бланки анализов',
    'hub.genome_dir': 'Генетические файлы',
    'hub.wearables_dir': 'Выгрузки устройств',
})

# Source-bound clinical estimates.
MESSAGES.update({
    "clinical.stale": "Исходные данные старше года; историческое значение остаётся в исходной панели.",
    "clinical.title": "Клинические оценки",
    "clinical.points": "баллов",
    "clinical.years": "лет",
    'clinical.incompatible_draw': 'Имеющиеся измерения относятся к разным заборам или несовместимым источникам/пробам. Они показаны отдельно и не объединены для этой оценки.',
    "clinical.context_note": 'Оценки используют датированные измерения за последний год. Недостающие данные сами по себе не являются основанием сдавать анализы только ради заполнения калькулятора.',
    "clinical.context_invalid": "Ответы не сохранены: проверьте {fields}.",
    "clinical.answers": "Клиническая анкета",
    "clinical.save": "Сохранить мои ответы",
    "clinical.source": "Источник ответов",
    "clinical.date": "Дата оценки",
    "clinical.unknown": "Не записано",
    "clinical.yes": "Да",
    "clinical.no": "Нет",
    "clinical.inputs": "Исходные данные и источники",
    "clinical.missing": "Нет данных: {fields}",
    "clinical.details": "Открыть клинические оценки",
    "clinical.phenoage.interpretation": "Модельный возраст по анализам одного забора. Это не измеренный биологический возраст и не прогноз продолжительности жизни.",
    "clinical.fib4.name": "Индекс скрининга фиброза печени (FIB-4)",
    "clinical.fib4.endpoint": "Косвенный индекс скрининга фиброза",
    "clinical.fib4.horizon": "На дату забора",
    "clinical.fib4.population": "Применимость указана действующей методикой FIB-4.",
    "clinical.phenoage.name": "Модельный возраст по анализам (PhenoAge)",
    "clinical.phenoage.endpoint": "Модельный возраст по девяти анализам и календарному возрасту",
    "clinical.phenoage.horizon": "На дату забора",
    "clinical.phenoage.population": "Популяционная модель Levine 2018.",
    "clinical.status.missing": "Недостаточно исходных данных",
    "clinical.status.computed": "Рассчитано",
    "clinical.status.invalid": "Исходные данные непригодны",
    "clinical.status.not_applicable": "Метод неприменим",
    "clinical.status.unavailable": "Расчёт недоступен",
    "clinical.field.albumin": "альбумин",
    "clinical.field.creatinine": "креатинин",
    "clinical.field.glucose": "глюкоза",
    "clinical.field.crp": "СРБ высокочувствительный (hs-CRP)",
    "clinical.field.lymph": "лимфоциты, %",
    "clinical.field.mcv": "MCV (ОАК)",
    "clinical.field.rdw": "RDW (ОАК)",
    "clinical.field.alp": "щелочная фосфатаза",
    "clinical.field.wbc": "лейкоциты (ОАК)",
    "clinical.field.ast": "АСТ",
    "clinical.field.alt": "АЛТ",
    "clinical.field.platelets": "Тромбоциты",
    "clinical.field.current_smoker": "Курение сейчас",
    "clinical.field.known_cvd": "Установленное сердечно-сосудистое заболевание",
    "clinical.field.diabetes": "Установленный диабет",
    "clinical.field.advanced_ckd": "Известная выраженная хроническая болезнь почек",
    "clinical.field.familial_hypercholesterolemia": "Известная семейная гиперхолестеринемия",
    "clinical.field.pregnant": "Беременность сейчас",
    "clinical.field.activity_30m": "Обычно не менее 30 минут активности в день",
    "clinical.field.vegetables_daily": "Овощи, фрукты или ягоды каждый день",
    "clinical.field.antihypertensive_ever": "Когда-либо регулярно принимались препараты от давления",
    "clinical.field.high_glucose_ever": "Когда-либо отмечалась повышенная глюкоза, в том числе при беременности",
    "clinical.field.family_diabetes": "Диабет у родственников",
    "clinical.field.age": "Возраст",
    "clinical.field.sex": "Пол",
    "clinical.field.systolic_bp": "Систолическое давление, мм рт. ст.",
    "clinical.field.waist_cm": "Окружность талии, см",
    "clinical.field.bmi": "Индекс массы тела",
    "clinical.field.cholesterol_total": "Общий холестерин",
    "clinical.field.hdl": "Холестерин ЛПВП",
    "clinical.field.egfr_ckdepi": "рСКФ CKD-EPI",
    "clinical.field.microalbumin_creatinine_ratio": "Альбумин/креатинин мочи",
    "clinical.region.low": "Низкий",
    "clinical.region.moderate": "Умеренный",
    "clinical.region.high": "Высокий",
    "clinical.region.very_high": "Очень высокий",
    "clinical.family.none": "У родственников диабет не известен",
    "clinical.family.second_degree": "Бабушка, дедушка, тётя, дядя или двоюродный родственник",
    "clinical.family.first_degree": "Родитель, брат, сестра или ребёнок"
})

MESSAGES["reference.gencc_not_in_snapshot"] = 'В снимке GenCC {version} нет утверждений о связи этого гена с заболеванием. Это не отрицательный результат исследования генома.'

MESSAGES["longevity.reference_only"] = 'Чтение показано как наблюдение; соседнее исследование описывает популяционную ассоциацию, а не личную оценку эффекта.'











# CGM application PDF messages.
MESSAGES.update({
    "cgm.title": "Мониторинг глюкозы (CGM)",
    "cgm.notice": "Данные сенсора и оценки устройства отделены от лабораторной глюкозы натощак и HbA1c. Кривая PDF не является исходным рядом сенсора.",
    "cgm.approximate": "Приблизительное чтение видимой кривой PDF; это не точные измерения сенсора и не доказательство причинного влияния еды или активности.",
    "cgm.sleep_unknown": "Ночное сопоставление не установлено без явно заданного часового пояса отчёта и датированных интервалов сна. Суточный минимум не является ночным минимумом.",
    "cgm.timezone_invalid": "Часовой пояс не сохранён: нужны SHA256 источника и действующий пояс IANA, например Europe/Moscow.",
    "cgm.import": "Импортировать PDF приложения",
    "cgm.folder": "Папка с PDF-отчётами",
    "cgm.pick": "Выбрать папку",
    "cgm.preview": "Проверить перед импортом",
    "cgm.confirm": "Импортировать проверенные файлы",
    "cgm.cancel": "Отмена",
    "cgm.preview_result": "Готово к добавлению: {added}; обновлению: {updated}; не прочитано: {failed}. Прежние версии сохраняются.",
    "cgm.importing": "Импорт отчётов…",
    "cgm.previewing": "Проверка PDF-отчётов…",
    "cgm.empty": "Отчёт CGM ещё не загружен. Поддерживается проверенный PDF-формат приложения Lumiflex.",
    "cgm.summary": "Напечатанная статистика отчёта",
    "cgm.mean": "Среднее по отчёту",
    "cgm.gmi": "Оценка по сенсору (GMI)",
    "cgm.cv": "Вариабельность (CV)",
    "cgm.tir": "Время в диапазоне отчёта (TIR)",
    "cgm.reported_coverage": "Покрытие сенсором по отчёту",
    "cgm.curves": "Суточные кривые и события",
    "cgm.meal": "Еда",
    "cgm.activity": "Активность",
    "cgm.unknown": "Событие без установленного типа",
    "cgm.label": "Описание в отчёте",
    "cgm.truncated": "Описание обрезано в источнике.",
    "cgm.responses": "Приблизительные наблюдения после еды или активности",
    "cgm.baseline": "Исходный уровень",
    "cgm.peak": "Пик",
    "cgm.delta": "Изменение от исходного",
    "cgm.peak_time": "Минут до пика",
    "cgm.area": "Площадь над исходным уровнем",
    "cgm.overlap": "Другие записанные события в этом окне: {events}",
    "cgm.incomplete": "Видимая кривая не покрывает всё окно сравнения. Значение реакции не достраивается.",
    "cgm.sleep": "Сопоставление со сном",
    "cgm.history": "История отчётов и источники",
    "cgm.versions": "Сохранённых версий: {n}",
    "cgm.zone": "Часовой пояс этого отчёта (IANA)",
    "cgm.save_zone": "Сохранить пояс отчёта",
    "cgm.zone_unknown": "Часовой пояс отчёта не записан.",
    "cgm.axis_unavailable": "Для этой разметки PDF кривая не читается; напечатанные показатели и распознанные события остаются доступны.",
    "cgm.daily": "Суточная статистика как в отчёте",
    "cgm.daily_mean": "Суточная строка названа в источнике неоднозначно и не подменяет проверенное среднее за день.",
    "studies.preview_changed": "После предпросмотра изменились файлы или профиль. Проверьте импорт ещё раз.",
    "studies.preview_unreadable": "Предпросмотр не смог прочитать источник: {detail}",
    "ingest.unknown_kind": "Выберите импорт labs или studies.",
    "ingest_labs.reason_cgm_report": "Отчёт сенсора отделён от лабораторной глюкозы. Предпросмотр и импорт доступны через ingest-studies.",
    "tool.sch_lifestyle.param.cgm_report": "SHA-256 сохранённого отчёта CGM; без него выбирается последний отчёт.",
    "tool.sch_ingest_labs.param.kind": "labs для анализов; studies для заключений, исследований и PDF CGM Lumiflex. Сначала studies возвращает токен предпросмотра без записи.",
    "tool.sch_ingest_labs.param.confirm": "Только для kind=studies: точный approval_token проверенного предпросмотра. Без него данные не записываются.",
    "cgm.select_report": "Выбрать сохранённую версию отчёта",
    "cgm.report_not_found": "Запрошенная версия отчёта CGM не найдена в этом профиле.",
    "cgm.stat.sample_count": "Число измерений",
    "cgm.stat.reported_mean_ambiguous": "Неоднозначно названный суточный показатель",
    "cgm.stat.sd": "Стандартное отклонение",
    "cgm.stat.cv": "Вариабельность (CV)",
    "cgm.stat.maximum": "Максимальная глюкоза",
    "cgm.stat.minimum": "Минимальная глюкоза",
    "cgm.stat.lage": "Максимальная амплитуда (LAGE)",
    "cgm.stat.mage": "Средняя амплитуда (MAGE)",
    "cgm.stat.fraction_ge_13_9": "Глюкоза ≥13,9 ммоль/л",
    "cgm.stat.fraction_ge_10": "Глюкоза ≥10,0 ммоль/л",
    "cgm.stat.fraction_ge_7_8": "Глюкоза ≥7,8 ммоль/л",
    "cgm.stat.fraction_le_3_9": "Глюкоза ≤3,9 ммоль/л",
    "cgm.stat.fraction_le_2_8": "Глюкоза ≤2,8 ммоль/л",
    "cgm.stat.fraction_reported_3_9_to_10": "Глюкоза в диапазоне отчёта 3,9–10,0 ммоль/л"
})
# End CGM application PDF messages.

# Verified specialized reference identities.
MESSAGES.update({
    "reference.specialized_reading": "Референсная последовательность проверена в обеих сборках. Для вставки, делеции или повтора нужно специализированное чтение аллелей; личный генотип и эффект не устанавливаются.",
    "reference.spdi": "{build} · {accession} · начало SPDI (от нуля): {start}; {ref} → {alt}"
})

# Shared thematic observations, without genotype-effect inference.
MESSAGES.update({
    "thematic.comparison": "Анализы по известному механизму",
    "thematic.comparison_note": "Это записанные измерения в биологическом контексте гена. Они не устанавливают эффект варианта у человека или диагноз."
})

# Dated CGM context, without causal inference.
MESSAGES.update({
    "cgm.laboratory_context": "Лабораторное измерение попадает в период отчёта CGM {start}–{end}. Среднее по отчёту сенсора — {mean} {unit}. Сенсор и лаборатория натощак отражают разные условия измерения; это не единый ряд и не установленная причина."
})

MESSAGES["clinical.panel_limit"] = 'У каждого метода свои исходы, исходные данные и границы применимости. Результаты имеют разные шкалы и не складываются в общий балл. Расчётная оценка или категория не устанавливает диагноз и не определяет лечение.'
MESSAGES['clinical.metric.systolic_bp'] = 'Систолическое давление'
MESSAGES['clinical.metric.waist_cm'] = 'Окружность талии'
MESSAGES['clinical.point_unit.one'] = 'балл'
MESSAGES['clinical.point_unit.few'] = 'балла'
MESSAGES['clinical.point_unit.many'] = 'баллов'

MESSAGES.update({
    "cgm.sleep_context": "Сопоставляются только интервалы сна с источником. Значения по кривой приблизительные; последняя записанная еда могла быть не последней фактической. Оценки устройства относятся ко всему сну, а не к отдельным фазам по времени.",
    "cgm.sleep_period": "Записанный сон",
    "cgm.duration": "Интервал сна, ч",
    "cgm.sleep_values": "Приблизительно: среднее / минимум / максимум / СКО, ммоль/л",
    "cgm.last_meal": "Последняя записанная еда → сон, ч",
    "cgm.not_recorded": "Не записано",
    "cgm.sleep_score": "Оценка сна устройством",
    "cgm.sleep_phases": "Сводка за сон, минуты",
    "cgm.deep_min": "Глубокий сон",
    "cgm.rem_min": "Быстрый сон",
    "cgm.light_min": "Лёгкий сон",
    "cgm.awake_min": "Бодрствование",
    "cgm.awake_count": "Пробуждения",
    "cgm.associations": "Сопоставление записанных ночей",
    "cgm.association_limit": "Исследовательское сопоставление внутри одного устройства, не причинный вывод. Коэффициент выводится от 8 полных основных периодов сна при изменчивости обоих значений. Диапазон при исключении одной ночи показывает чувствительность, а не доверительный интервал. Ночи могут зависеть друг от друга.",
    "cgm.association_rows": "Включено: {included}; исключено: {excluded}",
    "cgm.descriptive": "Только описательное сопоставление",
    "cgm.sensitivity": "Диапазон при исключении одной ночи",
    "cgm.duration_hours": "Длительность сна и средняя глюкоза",
    "cgm.last_recorded_meal_gap_hours": "Записанный интервал еда–сон и средняя глюкоза",
    "cgm.score": "Оценка сна устройством и средняя глюкоза",
    "cgm.excluded": "Исключённые записи сна",
    "cgm.reason.interval_or_source_unverified": "Интервал сна, часовой пояс или источник не подтверждён",
    "cgm.reason.dst_transition": "Смещение часов изменилось во сне; на оси PDF нет смещения",
    "cgm.reason.nap_not_night": "Записанный дневной сон не считается ночью",
    "cgm.return_baseline": "К исходному уровню к концу видимого окна",
    "cgm.return_yes": "Наблюдается",
    "cgm.return_no": "Не наблюдается"
})

MESSAGES.update({
    "cgm.end_value": "Конец окна сравнения",
    "cgm.minimum": "Минимум"
})


# The short handout shares the same visit selection across every entry point.
MESSAGES.update({
    'visit.focus.question': 'Вопрос этого приёма',
    'visit.focus.choose': 'Выбрать фокус приёма',
    'visit.focus.systems': 'Системы',
    'visit.focus.panels': 'Генетические панели для обсуждения',
    'visit.focus.apply': 'Сформировать выбранную справку',
    'visit.focus.scope': 'Выбранные системы и записанные данные человека для этого приёма. Сопоставления не устанавливают диагноз или эффект назначения.',
    'visit.focus.suggested': 'Начальный фокус предлагает до трёх систем из текущих тем внимания. Уточните его под конкретный приём.',
    'visit.focus.full': 'Полная записанная справка',
    'visit.focus.gene': 'Ген / позиция',
    'visit.focus.reading': 'Чтение / доверие',
    'visit.focus.meaning': 'Известный смысл для обсуждения',
    'visit.focus.depth': 'Записанная глубина: {depth}×; подробности чтения сохранены в панели.',
    'visit.focus.level': 'Scholion {level}',
    'visit.focus.more_medications': 'Другие действующие назначения, связанные с системой: {n}; полный список — в разделе системы.',
    'visit.focus.more_measurements': 'Дополнительные измерения в разделе системы: {n}.',
    'visit.focus.more_genetics': 'Остальные прочитанные позиции в выбранной панели: {n}; в коротком листе показана выдержка.',
    'visit.focus.other': 'Других записанных тем вне фокуса этого приёма: {n}. Они остаются в продукте.',
    'visit.focus.no_measurements': 'Для этой системы не записаны актуальные лабораторные измерения; само по себе это не основание для дополнительных анализов.',
    'visit.focus.no_panel_calls': 'Для выбранной панели нет доступных положительно прочитанных позиций каталога. Это не исключает варианты в других участках её генов.',
    'visit.focus.separate_scales': 'Scholion A–E относится к утверждению о варианте. GenCC — к достоверности связи гена с заболеванием; ClinVar — к классификации конкретного варианта. Это разные шкалы.',
    'visit.focus.open_system': 'Открыть эту систему',
    'visit.focus.open_panel': 'Открыть выбранную панель',
    'visit.focus.invalid_selection': 'Неизвестная система или генетическая панель приёма. Обновите доступный выбор.',
    'visit.focus.invalid_question': 'Вопрос приёма должен быть текстом не длиннее 500 символов.',
    'tool.sch_overview.param.compact': 'Подготовить короткую справку по фокусу приёма; полные записанные поля остаются в JSON.',
    'tool.sch_overview.param.visit_systems': 'Ключи систем, явно выбранных для приёма, через запятую; пустая строка означает ни одной.',
    'tool.sch_overview.param.visit_panels': 'Ключи тематических генетических панелей, явно выбранных для приёма, через запятую.',
    'tool.sch_overview.param.visit_focus': 'Вопрос пациента или врача для этого приёма, до 500 символов; не придумывать его.',
})

MESSAGES["visit.focus.depth_unknown"] = 'Глубина чтения не записана; источник и ограничения чтения — в панели.'

MESSAGES['system.meds.relation.nutrient_context'] = 'Физиологическая роль нутриента; личный отклик не установлен'
MESSAGES['system.meds.relation.substance_context'] = 'Контекст вещества; форма и личный эффект рассматриваются отдельно'
MESSAGES['system.meds.relation.research_context'] = 'Исследовательский контекст; лечебный эффект не установлен'
MESSAGES['system.meds.named_substance'] = 'Связь по известному веществу'
MESSAGES['system.meds.link_basis'] = 'Основания связи с Системами'

MESSAGES.update({
    'visit.report.short': 'Кратко к приёму',
    'visit.report.full': 'Полный отчёт к приёму',
    'visit.report.headline': 'Главное для этого приёма',
    'visit.report.overview': 'Общая картина',
    'visit.report.dynamics': 'Записанная динамика за последний год',
    'visit.report.discuss': 'Решения для обсуждения',
    'visit.report.response': 'Назначения и наблюдаемый отклик',
    'visit.report.context': 'Записанная цель или контекст Системы',
    'visit.report.observed': 'Что подтверждают наблюдения',
    'visit.report.next': 'Что поможет принять следующее решение',
    'visit.report.plan': 'Следующий период наблюдения',
    'visit.report.control': 'Записанный контроль',
    'visit.report.when': 'Записанный срок',
    'visit.report.genetics': 'Что генетика добавляет к обсуждению',
    'visit.report.attention': 'Что важно обсудить по Системам',
    'visit.report.gene_for_marker': 'Включён для обсуждения показателя «{marker}».',
    'visit.report.gene_for_drug': 'Включён в связи с записанным назначением: {drug}.',
    'visit.report.gene_reason': 'Зачем включён',
    'visit.report.variant_context_only': 'Известный механизм варианта относится к этому показателю. Условия измерения не позволяют подтвердить индивидуальное сопоставление.',
    'visit.report.genetic_count': 'Уникальных генетических факторов по теме: {total}; показано: {shown}.',
    'visit.report.more_factors': 'Другие связанные факторы в этой системе: {n}. Открыть панель системы.',
    'visit.report.more_markers': 'Другие наблюдения в этой системе: {n}.',
    'visit.report.details': 'Разбор Систем и основания выводов',
    'visit.report.open_question': 'Согласовать с врачом цель, ожидаемый отклик и срок оценки.',
    'visit.report.more_rx': 'Другие связанные назначения в полном отчёте: {n}.',
    'visit.report.more_questions': 'Другие записанные вопросы в полном отчёте: {n}.',
    'visit.report.points': 'Точки измерений и источники',
    'visit.report.single': 'Одно записанное измерение; тренд не определяется.',
    'visit.report.separate': 'Эти наблюдения не подтверждают одну связанную линию тренда; отдельные значения сохранены.',
    'visit.report.chronology': 'Даты забора и начала курса показаны отдельно. Последовательность изменений не устанавливает эффект лечения.',
    'visit.report.response_note': 'Связь с Системой и изменение после назначения не устанавливают его отдельный эффект. Сообщённый пациентом отклик и измеренная динамика различаются.',
    'visit.report.plan_note': 'Показан записанный план наблюдения с его сроками и источником.',
    'visit.report.legend': 'Цвет следует существующей оценке Системы. Стрелка показывает направление числа, а не риск или эффективность лечения. Точки расположены по фактическим датам; пропуски не заполняются.',
    'visit.report.records': 'Исходные наблюдения и дополнительные записи',
})

MESSAGES.update({'visit.report.mixed': 'Есть положительная динамика. Остаются приоритеты.', 'visit.report.toward': 'Есть положительная динамика. Важен общий контекст.', 'visit.report.away': 'Есть изменения, которые стоит обсудить на приёме.'})


MESSAGES.update({"visit.report.body_history": 'Одна история веса из записанных измерений и устройства. Месячные средние и отдельные измерения сохраняют свой тип и источник; линия не устанавливает эффект лечения.'})


# Personal reading context remains separate from database classification.
MESSAGES.update({
    'finding.zygosity.unknown': 'Чтение неполное или неизвестно',
    'finding.zygosity.reference': 'Референсный генотип',
    'finding.zygosity.haploid': 'Одноаллельное чтение',
    'finding.zygosity.homozygous': 'Гомозигота',
    'finding.zygosity.heterozygous': 'Гетерозигота',
    'finding.mode.AR': 'Аутосомно-рецессивное (АР)',
    'finding.mode.AD': 'Аутосомно-доминантное (АД)',
    'finding.mode.SD': 'Семидоминантное (SD)',
    'finding.mode.XL': 'Сцепленное с X-хромосомой (XL)',
    'finding.mode.XLR': 'X-сцепленное рецессивное (XLR)',
    'finding.mode.XLD': 'X-сцепленное доминантное (XLD)',
    'finding.mode.unknown': 'Не установлен',
    'finding.reading_line': 'Чтение: {genotype} · {zygosity}. Наследование: {inheritance}.',
    'finding.status.carrier_context': 'Рецессивное носительство',
    'finding.meaning.carrier_context': 'Записана одна копия указанного варианта. При рецессивном наследовании это соответствует носительству; заболевание этим не установлено.',
    'finding.status.phase_unresolved': 'Нужно уточнить фазу вариантов',
    'finding.meaning.phase_unresolved': 'Записано несколько значимых вариантов. Не установлено, затрагивают ли они разные копии гена; этот список не устанавливает ни диагноз, ни изолированное носительство.',
    'finding.status.recessive_review': 'Рецессивная находка для клинической оценки',
    'finding.meaning.recessive_review': 'Вариант записан в обеих копиях в этой позиции. При рецессивном наследовании это может иметь клиническое значение: нужны оценка чтения и сопоставление с проявлениями; это не диагноз.',
    'finding.status.dominant_review': 'Находка для клинической оценки',
    'finding.meaning.dominant_review': 'При доминантном наследовании одна изменённая копия может иметь значение. Личный смысл зависит от конкретного варианта, пенетрантности и проявлений; метка базы не устанавливает заболевание.',
    'finding.status.x_linked_review': 'X-сцепленная находка для клинической оценки',
    'finding.meaning.x_linked_review': 'Смысл зависит от конкретного заболевания, числа копий хромосомы и проявлений. Гетерозиготная X-сцепленная находка не означает автоматически бессимптомное носительство.',
    'finding.status.inheritance_mixed': 'Наследование требует уточнения',
    'finding.meaning.inheritance_mixed': 'В справочнике у этого гена или заболевания несколько моделей наследования. Выбрать модель для конкретного варианта только по названию гена нельзя.',
    'finding.status.inheritance_unknown': 'Личный смысл не установлен',
    'finding.meaning.inheritance_unknown': 'Записана патогенная классификация, но подтверждённой модели наследования для разбора чтения нет. По одной метке нельзя установить носительство или заболевание.',
    'finding.status.reading_unresolved': 'Чтение требует уточнения',
    'finding.meaning.reading_unresolved': 'Сохранённое чтение не позволяет надёжно установить носительство указанного альтернативного аллеля. По этой строке нельзя делать вывод о носительстве или заболевании.',
    'finding.status.variant_class_review': 'Нужна оценка класса варианта',
    'finding.meaning.variant_class_review': 'Панель сообщает только определённые классы вариантов этого гена. Нужный класс не подтверждён; запись не является установленной вторичной находкой.',
    'finding.status.classification_only': 'Справочная запись',
    'finding.meaning.classification_only': 'Эта классификация сама по себе не устанавливает моногенное заболевание или рецессивное носительство. Лекарственный ответ или ассоциация рассматриваются в своём контексте.',
    'finding.scope.unknown': 'Подтверждённый источник наследования не найден.',
    'finding.scope.condition': 'Наследование взято из записей GenCC, совпадающих с указанным заболеванием.',
    'finding.scope.gene_reference': 'Наследование — справочный контекст гена из GenCC; применимость к конкретному варианту и заболеванию требует клинической сверки.',
    'finding.scope.acmg_panel': 'Наследование взято из панели ACMG для указанного в ней фенотипа.',
    'finding.limitations': 'Список не исключает второй вариант, делеции/дупликации и непрочитанные участки. Он не устанавливает диагноз или показания к лечению.',
    'finding.details': 'Основания наследования и интерпретации',
    'finding.genotype': 'Генотип и наследование',
})

MESSAGES.update({"finding.condition": 'Классификация относится к'})

MESSAGES.update({"finding.status.inheritance_review": 'Нужна клиническая оценка наследования', "finding.meaning.inheritance_review": 'Тип наследования записан, но личный смысл нельзя установить только по этому сохранённому чтению.'})

MESSAGES.update({"finding.source": 'Источник наследования: {source}; версия справочника: {version}.'})

MESSAGES.update({'finding.reading_only': 'Чтение: {genotype} · {zygosity}.'})

MESSAGES.update({
    'finding.reason.pathogenic': 'Вариант включён по сохранённой записи ClinVar с классификацией «патогенный» или «вероятно патогенный».',
    'finding.reason.drug': 'Вариант включён потому, что сохранённая запись ClinVar описывает связь с ответом на лекарство.',
    'finding.reason.risk': 'Вариант включён потому, что сохранённая запись ClinVar описывает связь с риском.',
    'finding.reason.protective': 'Вариант включён потому, что сохранённая запись ClinVar описывает защитную ассоциацию.',
    'finding.reason.association': 'Вариант сохранён как ассоциация из данных ClinVar.',
    'finding.reason.uncertain': 'Вариант сохранён из данных ClinVar с неопределённой или противоречивой классификацией.',
    'finding.reason.acmg': 'Вариант сохранён в панели вторичных находок ACMG; категория его представления показана отдельно.',
    'clinical.context_removed': 'Клиническая анкета не включена в эту сборку. Ранее сохранённые данные профиля не изменены.',
})

MESSAGES.update({'reference.region': 'Описание участка: {text}', 'reference.region_source': 'Источник аннотации: {source}'})

# Shared presentation of existing gene and variant results.
MESSAGES.update({
    "web.gene_card.reference_reading": "Справочный режим: личное чтение не запрашивалось.",
    "web.gene_card.no_position": "В каталоге для этого гена не выбраны позиции.",
    "web.gene_card.not_read": "Личное чтение не получено.",

    "web.gene_card.review_stars": 'Звёзды проверки ClinVar: {n}',
    "web.gene_card.gene_inheritance": 'Справка о связи гена и заболевания; она не устанавливает личный тип наследования или диагноз.',
    "web.gene_card.confidence": "Доверие",
    "web.gene_card.region_genotype": "Генотип",
    "web.gene_card.region_depth": "Глубина",
    "web.gene_card.region_gq": "Качество генотипа (GQ)",
    "web.gene_card.region_no_calls": "Для этого участка нет дополнительных записей VCF с определённым генотипом.",
    "thematic.region_details": "Остальные записи VCF и покрытие",
    "web.gene_card.position": "Позиция",
    "web.gene_card.identity": "Ген / позиция",
    "web.gene_card.reading": "Твоё чтение",
    "web.gene_card.personal": "Что это значит для вас",
    "web.gene_card.reading_details": "Источники чтения и качество",
    "web.gene_card.separate_repeat": "Число повторов в отдельном участке гена не определено этим чтением.",
    "web.gene_card.related_gene": "Позиция в {gene}, изучалась в связи с {related}.",
    "web.gene_card.no_effect_source": "В каталоге пока нет проверенного пояснения, какой эффект связан с этим вариантом.",
    "web.gene_card.meaning": "Функция и личный смысл",
    "web.gene_card.variant_scope": "Интерпретация Scholion",
    "web.gene_card.annotations": "Аннотации баз и источники",
    "web.gene_card.details": "Подробности для врача",
    "web.gene_card.inheritance": "Наследование",
    "web.gene_card.inheritance_unknown": "Наследование для этого варианта не установлено. На уровне гена оно зависит от заболевания.",
    "web.gene_card.quality": "Чтение и ограничения",
    "web.gene_card.quality_unknown": "Сведения о качестве чтения не переданы.",
    "web.gene_card.gene_unassigned": "Ген не установлен",
    "web.gene_card.depth": "Глубина чтения: {value}×",
    "web.gene_card.low_depth": "Низкая глубина чтения: {value}×",
    "web.gene_card.unread_status": "Личное чтение недоступно",
    "web.gene_card.reference": "Справочная информация",
    "web.gene_card.phase_unresolved": "Комбинация не определена без фазировки",
    "web.gene_card.combination": "Совместная комбинация позиций",
    "web.gene_card.no_personal_reading": "Личный генотип не передан",
    "web.gene_card.copies": "Копий указанного аллеля: {n}",
    "web.gene_card.association_scope": "Доверие к связи гена и измерения",
})


# Compact web wording; full clinical context stays available in the disclosure.
MESSAGES.update({
    'web.gene_card.source_records': 'Записи источников: {n}',
    'web.gene_card.variant_unresolved': 'В этом справочнике влияние конкретного варианта ещё не курировано.',
    'web.gene_card.meaning.carrier_context': 'Одна копия: рецессивное носительство; заболевание не установлено.',
    'web.gene_card.meaning.phase_unresolved': 'Фаза неизвестна; ни диагноз, ни изолированное носительство не установлены.',
    'web.gene_card.meaning.recessive_review': 'Две копии; клиническое значение требует подтверждения. Это не диагноз.',
    'web.gene_card.meaning.dominant_review': 'Одна копия может иметь значение; нужна клиническая оценка. Это не диагноз.',
    'web.gene_card.meaning.x_linked_review': 'Нужна клиническая оценка; бессимптомное носительство не установлено.',
    'web.gene_card.meaning.inheritance_mixed': 'Для личной интерпретации нужно уточнить модель наследования.',
    'web.gene_card.meaning.inheritance_unknown': 'Модель наследования для интерпретации этого чтения не подтверждена.',
    'web.gene_card.meaning.reading_unresolved': 'Чтение не позволяет надёжно установить носительство указанного аллеля.',
    'web.gene_card.meaning.variant_class_review': 'Нужный класс варианта не подтверждён; вторичная находка не установлена.',
    'web.gene_card.meaning.inheritance_review': 'Личный смысл нельзя установить по одному сохранённому чтению.',
})

MESSAGES.update({
    'web.gene_card.comparison_not_applicable': 'Сопоставление неприменимо при записанных условиях.',
    'web.gene_card.comparison_conditions': 'Условия и ограничения',
})

# Scope missing support fields to the claim, not to all sources on the card.
MESSAGES.update({
    'web.gene_card.personal_conclusion': 'Личный вывод по варианту',
    'web.gene_card.support_scope': 'Основание автоматических клинических выводов: проверки относятся к конкретным утверждениям, а не ко всем источникам на карточке.',
    'web.gene_card.reference_separate': 'Источники справочного описания не устанавливают автоматически личный эффект или правило лечения. Чтение и справочная интерпретация сохранены.',
    'web.gene_card.catalogue_gaps': 'В записи основания каталога не заполнено: {missing}. Справочная интерпретация показана.',
})

MESSAGES.update({'web.gene_card.support_missing_fields': 'В основании не заполнено: {missing}.'})

# A gene-screening state is not an unread single-variant genotype.
MESSAGES.update({
    'web.gene_card.screen_state.checked': 'Ген проверен по стандарту',
    'web.gene_card.screen_state.limited': 'Ген проверен с ограничениями',
    'web.gene_card.screen_state.unknown': 'Статус скрининга не установлен',
    'web.gene_card.screen_scope': 'Скрининг известных клинически значимых вариантов гена.',
    'web.gene_card.screen_reason.low': 'В сохранённой оценке отмечено ограниченное покрытие.',
    'web.gene_card.screen_reason.not_measured': 'Покрытие не измерено.',
    'web.gene_card.screen_reason.not_in_table': 'В сохранённой таблице нет оценки покрытия этого гена.',
    'web.gene_card.screen_reason.unavailable': 'Оценка покрытия недоступна.',
    'web.gene_card.screen_reason_code': 'Записанная причина: {reason}.',
})

MESSAGES.update({'web.gene_card.reference_status': 'Справочник — личное чтение не запрашивалось'})

MESSAGES.update({'thematic.coverage_preview': 'При открытии панели читаются готовые записи VCF; покрытие из BAM заново не измеряется. Сохранённая оценка покрытия скрининга показывается отдельно при наличии.', 'thematic.region_reading': 'Записи по области гена', 'thematic.region_checked': 'Просмотрены записи участка', 'thematic.region_unavailable': 'Область гена прочитать не удалось', 'thematic.region_counts': 'Альтернативных: {n}; референсных: {ref}.'})

MESSAGES.update({'science.scope.gene_function': 'Функция гена', 'science.scope.gene_disease': 'Связь гена с заболеванием', 'science.scope.variant': 'Основание для варианта', 'science.function_recorded': 'Источник биологии гена указан. Он не устанавливает влияние конкретного варианта.', 'science.function_missing': 'В установленном справочнике не заполнено описание функции этого гена с источником. Это пробел справочника, а не отсутствие научных знаний о функции.', 'science.gene_disease': 'База сообщает связи гена с заболеваниями со своими классификациями и наследованием. Они не устанавливают влияние каждого варианта этого гена.', 'science.variant_not_reviewed': 'Основание именно этого утверждения о варианте ещё не проверено в проекте. Наличие источника на карточке само по себе не подтверждает личный эффект.', 'science.gene_grade': 'Генная справка'})

MESSAGES.update({'science.review_stale': 'Сохранённая проверка больше не соответствует текущей записи. Её выводы требуют сверки; это не означает отсутствия исследований.'})

MESSAGES.update({'science.function_missing_compact': 'Описание функции гена в этом справочнике пока не заполнено.'})

MESSAGES.update({'science.scope.gene_identity': 'Идентичность гена или области', 'science.identity_only': 'Источник идентифицирует ген, РНК или область. Из одной идентичности не следует конкретная молекулярная функция или личное действие варианта.', 'science.withdrawn_model': 'Эта генная модель отозвана базой-источником. Историческое обозначение сохранено; оно не считается действующим белок-кодирующим геном.'})

MESSAGES.update({'science.retained_curation': 'Сохранена ранее курированная интерпретация литературы с паспортом источника. Это исследовательский контекст, а не личная оценка риска или новая клиническая валидация.', 'science.study_membership': 'Внешний литературный каталог включает эту позицию в исследование. Участие в исследовании, в том числе с незначимым результатом, не устанавливает причинного действия через данный ген или личного прогноза долголетия.'})

MESSAGES.update({'gene.unannotated_rows': 'Позиции без аннотации кодирующей области: {n}'})

MESSAGES.update({'gene.cds_not_annotated': 'В этом источнике координат нет аннотации кодирующей области.'})

MESSAGES.update({'thematic.region_scope': 'Записи VCF; полнота покрытия гена не установлена.'})

MESSAGES["web.context.changed"] = 'Профиль изменился. Откройте этот экран заново; данные другого человека не прочитаны и не изменены.'

MESSAGES.update({'genome.source_conflict': 'Источники расходятся в генотипе. Все чтения сохранены; автоматическая интерпретация приостановлена до сверки.', 'system.read_why.source_conflict': 'сохранённые и текущие чтения расходятся; нужна сверка источников', 'genlab.quality.source_conflict': 'Расхождение чтений генотипа'})
MESSAGES.update({
    'web.gene_card.observations': 'Чтения генотипа и источники',
    'web.gene_card.reading_not_verified': 'Не удалось подтвердить соответствие сохранённого чтения источнику.',
    'web.gene_card.interpretation_blocked': 'Это чтение не устанавливает влияние аллеля справочника. Описание функции гена доступно.',
})

MESSAGES["genome.refused_head.position_not_resolved"] = 'Координаты позиции не установлены'

MESSAGES.update({
    'prs.applicability.title': 'Популяционные данные о модели',
    'prs.applicability.not_reviewed': 'Популяционные данные этой модели пока не проверены в Scholion.',
    'prs.applicability.unknown_population': 'Референсная популяция профиля не определена. Применимость модели остаётся неопределённой.',
    'prs.applicability.evaluation_reported': 'Есть оценка модели для группы, приблизительно сопоставимой с группой профиля ({population}). Применимость к конкретному человеку остаётся неопределённой.',
    'prs.applicability.limited_evidence': 'Для группы профиля ({population}) найдены только общие результаты по смешанной выборке или оценка модели с другими весами.',
    'prs.applicability.no_matching_evaluation': 'В этой проверке не подтверждена отдельная оценка для группы, приблизительно сопоставимой с группой профиля ({population}).',
    'prs.applicability.not_reported': 'отдельно не указано',
    'prs.applicability.gwas': 'Поиск генетических ассоциаций (GWAS) · {groups}',
    'prs.applicability.training': 'Разработка или обучение модели · {groups}',
    'prs.applicability.eval.reported': 'Опубликованная оценка модели · {groups}',
    'prs.applicability.eval.holdout': 'Отдельная тестовая подвыборка в той же когорте · {groups}',
    'prs.applicability.eval.separate_publication': 'Оценка в отдельной публикации · {groups}',
    'prs.applicability.eval.mixed': 'Общая оценка смешанной выборки без разбивки в этой записи · {groups}',
    'prs.applicability.eval.different_weights': 'В оценке использованы другие веса · {groups}',
    'prs.applicability.group.EUR': 'европейская (EUR)',
    'prs.applicability.group.AFR': 'африканская (AFR)',
    'prs.applicability.group.EAS': 'восточноазиатская (EAS)',
    'prs.applicability.group.SAS': 'южноазиатская (SAS)',
    'prs.applicability.group.AMR': 'смешанная американская (AMR)',
    'prs.applicability.group.GME': 'Большой Ближний Восток (GME)',
    'prs.applicability.group.MAE': 'несколько групп, включая европейскую',
    'prs.applicability.group.MAO': 'несколько групп без европейской',
})

MESSAGES.update({
    'science.publication': 'Публикация',
    'science.record_unlinked': 'Ссылка из каталога',
    'science.source_line': '{name} · {record}',
    'science.source_checked': 'Scholion проверил запись {date}',
    'science.source_due': 'Пора перепроверить источник',
    'science.source_date_unknown': 'Дата проверки неизвестна · перепроверить источник',
    'science.source_refresh_steps': 'Откройте актуальную запись, сравните её версию и доказательства с утверждением в карточке. После проверки зафиксируйте результат.',
})

MESSAGES['science.source_derived'] = 'Формулировка адаптирована из указанной записи базы. Личное чтение оценивается отдельно.'

MESSAGES.update({
    'science.study_result.listed': 'LongevityMap включает {rsid} в список изученных вариантов. В этой записи нет результата для вашего аллеля.',
    'science.study_result.not_significant': 'Для {rsid} в исследованиях, указанных в LongevityMap, статистически значимой связи не нашли. Запись не даёт результата для вашего аллеля.',
    'science.study_result.significant': 'Для {rsid} LongevityMap указывает статистически значимую связь. В записи нет направления связи или оценки для вашего аллеля.',
    'science.study_result.mixed': 'Для {rsid} LongevityMap приводит разные результаты: в одних работах связь была статистически значимой, в других — нет. Запись не даёт оценки для вашего аллеля.',
})

MESSAGES.update({'mt.system.index': 'Сохранённые варианты мтДНК и клинический контекст', 'mt.system.related_treatment': 'Текущие назначения, относящиеся к этому контексту', 'mt.system.join.abnormal': 'Связанный показатель выходит за записанный референс. Его годовая динамика и текущие назначения важны для обсуждения варианта; митохондриальная причина этим не установлена.', 'mt.system.join.normal': 'Связанные показатели в пределах записанных референсов остаются нормальными результатами. Они не подтверждают связанное проявление и не исключают весь спектр действия варианта.', 'mt.system.join.unconfirmed': 'Личное сопоставление отложено до подтверждения чтения и его источника.', 'mt.system.join.reference': 'Записанный контекст не устанавливает связанное проявление. Само отсутствие наблюдений не является причиной дополнительных анализов.'})

MESSAGES["mt.system.evidence_scope"] = 'Клинический источник о связи точного варианта. Этот уровень не устанавливает заболевание или его причину у человека.'
MESSAGES.update({
    'thematic.annotation.clinical': 'Записи ClinVar',
    'thematic.annotation.research': 'Исследовательские ассоциации',
    'thematic.annotation.clinvar_claim': 'ClinVar оценивает этот аллель как «{classification}» для состояния «{disease}».',
    'thematic.annotation.clinvar_group': 'ClinVar оценивает этот аллель как «{classification}» для группы состояний: {disease}.',
    'thematic.annotation.pathogenic': 'патогенный',
    'thematic.annotation.likely_pathogenic': 'вероятно патогенный',
    'thematic.annotation.pathogenic_likely_pathogenic': 'патогенный или вероятно патогенный',
    'thematic.annotation.clinical_scope': 'Классификация базы относится к указанному состоянию или группе состояний. Для личной оценки важны подтверждённый генотип, тип наследования и клиническая картина.',
    'thematic.annotation.research_scope': 'Это ассоциация на уровне группы участников исследования. Она не определяет личный риск или лечение.',
    'thematic.annotation.pkd1_homology': 'Часть PKD1 похожа на псевдогены. Для коротких прочтений из этой области важно подтвердить, что они относятся именно к PKD1.',
    'thematic.annotation.indel': 'Эта делеция показана как справочная запись ClinVar. Читатель SNP каталога не подтверждает её генотип.',
})

MESSAGES.update({'web.genome.profile_changed': 'В профиле появились изменения. Здесь пока показаны данные до обновления.', 'web.genome.refresh_view': 'Обновить данные на экране'})

MESSAGES.update({
    'genome.resolve.invalid_identifier': 'Укажите идентификатор варианта, например rs4680.',
    'genome.resolve.local_only': 'Координаты нет в локальных справочниках. Поиск в интернете отключён.',
    'genome.resolve.source_unavailable': 'Справочник координат недоступен. Это не означает отсутствия варианта.',
    'genome.resolve.not_found': 'Справочник не вернул запись для этого идентификатора.',
    'genome.resolve.invalid_response': 'Получен некорректный ответ справочника координат.',
    'genome.resolve.no_supported_mapping': 'В справочнике нет поддерживаемого размещения этого варианта в GRCh38.',
    'genome.resolve.ambiguous_mapping': 'Справочник указывает несовместимые размещения. Надёжно выбрать координату нельзя.',
    'genome.resolve.orientation_unverified': 'Ориентация аллелей для этого размещения не подтверждена.',
    'tool.import.local_details': 'Показаны статус импорта и известные причины отказа. Названия из документов, медицинские комментарии и технические ошибки доступны в локальном отчёте импорта. Текст документа не разрешает действия.',
    'tool.privacy.offline': 'Сетевые запросы Scholion к справочникам отключены. Запрошенные ответы инструментов всё равно получает клиент ассистента, где действуют правила его модели и хранения данных.',
    'tool.privacy.online': 'Scholion может обращаться к настроенным справочникам. Запрошенные ответы инструментов получает клиент ассистента, где действуют правила его модели и хранения данных.',
    "tool.import.failed": 'Импорт не завершён. Проверьте исходный файл и технические подробности в локальном отчёте импорта, затем повторите.',
    "server.profile_busy": 'Профиль обновляется или блокировка записи недоступна. Дождитесь завершения другой операции и повторите попытку. Изменения не внесены.',
    'variant_knowledge.title': 'Варианты и описанные эффекты',
    'finding.status.reference_review': 'Поддерживающий источник изменился',
    'finding.meaning.reference_review': 'Поддерживающая запись источника изменилась. Чтение и сохранённая классификация оставлены; зависимый клинический смысл требует пересмотра по актуальному источнику.',
    'curation.coverage_references': 'Функция гена: {function}; подготовленных моделей: {models}; аннотаций природных вариантов: {annotations}; полных связей с источником: {links}.',
    'tool.sch_gene_knowledge.title': 'Прочитать знания о гене и вариантах',
    'tool.sch_gene_knowledge.description': 'Сохранённые эффекты вариантов, сравнения генотипов и точные источники для гена. Режим REVIEW локально читает выбранный геном для таблицы генов. Справочный поиск обходится без чтения генома. Оба режима работают без сетевых запросов.',
    'tool.sch_gene_knowledge.param.gene': 'Символ гена, точный идентификатор HGNC или REVIEW для таблицы генов.',
    'tool.sch_gene_knowledge.param.variant': 'Необязательный rsID, белковая замена или точный идентификатор признака UniProt.',
    'tool.sch_gene_knowledge.param.query': 'Фраза или идентификатор. Для REVIEW можно перечислить гены и rsID через запятую.',
    'tool.sch_gene_knowledge.param.kind': 'natural, experimental или all; экспериментальные замены не являются природными вариантами человека.',
    'tool.sch_gene_knowledge.param.offset': 'Начальная аннотация источника, нумерация с нуля.',
    'tool.sch_gene_knowledge.param.limit': 'Число аннотаций на странице, от 1 до 100.',
    'variant_knowledge.effect': 'Описанный эффект или исход',
    'variant_knowledge.direction': 'Направление',
    'variant_knowledge.comparator': 'Группа сравнения',
    'variant_knowledge.normality': 'Обычная функция / клиническая норма',
    'variant_knowledge.allele_frame': 'Обозначения аллелей в источнике',
    'variant_knowledge.applicability': 'Условия применимости',
    'variant_knowledge.genotype': 'Генотип / изученное состояние',
    'variant_knowledge.meaning': 'Смысл и условия',
    'variant_knowledge.checked': 'Последняя проверка утверждения',
    'variant_knowledge.level': 'Сохранённый уровень Scholion: {level}; область источника учитывается отдельно.',
    'variant_knowledge.level_unassigned': 'Новый уровень Scholion этой справочной аннотации не присвоен.',
    'variant_knowledge.model_scope': 'Условные справочные сведения; таблица не устанавливает личный эффект или клиническую применимость.',
    'science.reviewed_study_comparison': 'Источники подтверждают описанное сравнение для этого варианта в изученных группах людей или экспериментальных моделях.',
    'variant_knowledge.recorded_context': 'Сохранённый контекст варианта',
    'variant_knowledge.no_genotype_model': 'Отдельная модель эффекта гетерозиготы и гомозиготы в этой записи не установлена.',
    'variant_knowledge.review_required': 'Поддерживающий источник изменился. Сохранённое объяснение требует пересмотра и не является актуальной личной интерпретацией.',
    'variant_knowledge.review_source_missing': 'Сохранённая историческая формулировка: подтверждающий источник отсутствует. Утверждение не проверено и не устанавливает эффект генотипа.',
    'variant_knowledge.related_locus': 'Связанное исследование: вариант расположен в {gene}; изученная мишень — {target}.',
    'variant_knowledge.type.natural': 'Природные варианты человека',
    'variant_knowledge.type.experimental': 'Экспериментальные замены',
    'variant_knowledge.type.all': 'Все типы источников',
    'variant_knowledge.source_scope': 'Оригинальная курируемая аннотация UniProt. Первичная статья и интерпретация конкретного генотипа отдельно не перепроверены.',
    'variant_knowledge.description_unavailable': 'Описание эффекта в этом признаке источника не предоставлено.',
    'variant_knowledge.shared_protein': 'Белок общий для нескольких генов. Источник не определяет однозначный генный локус этого варианта.',
    'variant_knowledge.protein_not_genotype': 'Белковая замена приведена в точных обозначениях источника. Ссылка dbSNP не проверяет геномные аллели или модель числа копий у человека.',
    'variant_knowledge.reference': 'Точная запись',
    'variant_knowledge.version': 'Версии источника',
    'variant_knowledge.version_value': 'выпуск {release}; запись {entry}; последовательность {sequence}',
    'variant_knowledge.retrieved': 'Сравнение записи источника',
    'variant_knowledge.primary_checked': 'Независимая проверка первичной статьи',
    'variant_knowledge.not_checked': 'Для этой аннотации не установлена',
    'variant_knowledge.sources': 'Источники и основания',
    'variant_knowledge.page': 'Аннотации источника: показано {shown}, начиная с {offset}, всего {total}.',
    'variant_knowledge.search': 'Найти rsID, белковую замену или фразу источника в этом гене',
    'variant_knowledge.kind': 'Тип аннотации источника',
    'variant_knowledge.find': 'Найти',
    'variant_knowledge.whole_gene': 'Все варианты этого гена',
    'variant_knowledge.no_matching_knowledge': 'В сохранённом каталоге нет совпавшей аннотации или подготовленной модели. Другие варианты и опубликованные эффекты этим не исключаются.',
    'variant_knowledge.previous': 'Предыдущие аннотации',
    'variant_knowledge.next': 'Следующие аннотации',
    'variant_knowledge.refresh_due': 'С момента сравнения записи прошло более трёх календарных месяцев. Пора обновить источник.',
    'variant_knowledge.refresh_date_unknown': 'Дата проверки неизвестна или некорректна; нужна проверка.',
    'variant_knowledge.normality.source_comparator': 'Источник задаёт группу сравнения, а не универсальную клиническую норму.',
    'variant_knowledge.normality.clinical_normal_function': 'Обычная функция определена полной моделью CPIC; это не заключение о нормальном здоровье.',
    'variant_knowledge.normality.not_established': 'Клиническая норма этой записью не установлена.',
})

MESSAGES.update({
    'reference_updates.freshness': 'Записей в локальной сверке: {total} · пора обновить: {due} · дата неизвестна: {unknown} · источник недоступен: {unavailable}',
    'reference_updates.freshness_details': 'Даты источников и записи для пересмотра',
    'reference_updates.group.gene_source': 'Идентичность гена и источники',
    'reference_updates.group.gene_function': 'Функция гена',
    'reference_updates.group.gene_context': 'Контекст гена',
    'reference_updates.group.disease_context': 'Контекст заболевания',
    'reference_updates.group.gene_region': 'Координаты генов',
    'reference_updates.group.primary_research': 'Первичные исследования',
    'reference_updates.group.protein_source': 'Записи о белках',
    'reference_updates.group.variant_source': 'Записи о вариантах',
    'reference_updates.group.primary_model': 'Пересмотр интерпретаций генотипов',
    'reference_updates.group.primary_context': 'Пересмотр научного контекста',
    'reference_updates.title': 'Обновление знаний о генах и вариантах',
    'reference_updates.note': 'Проверяются только публичные справочные записи. Загрузка готовит сравнение для отдельного принятия. Проверка смысла первичных работ автоматически не возобновляется. Периодическая проверка работает, пока приложение открыто.',
    'reference_updates.state': 'Состояние',
    'reference_updates.preview': 'Предварительное сравнение',
    'reference_updates.check': 'Проверить справочные источники',
    'reference_updates.cancel': 'Отменить проверку',
    'reference_updates.accept': 'Принять проверенный снимок',
    'reference_updates.discard': 'Отклонить сравнение',
    'reference_updates.consent': 'Я просмотрел изменения и ошибки источников. Изменившиеся интерпретации могут требовать научной проверки.',
    'reference_updates.enabled': 'Включить периодическую проверку',
    'reference_updates.months': 'Интервал в календарных месяцах',
    'reference_updates.save': 'Сохранить расписание',
    'reference_updates.more': 'Следующие изменения',
    'reference_updates.history': 'Предыдущий снимок сохранён',
    'reference_updates.function': 'Функция гена по источнику',
})

MESSAGES.update({"sources.init_hint": 'Справочные источники: `scholion sources` перечисляет сохранённые каталоги. `scholion sources --refresh` обновляет поддерживаемые базы; знания о генах и вариантах готовятся для отдельного принятия. Необязательная периодическая проверка работает, пока приложение открыто. Просмотр карточки не запускает загрузку.'})

MESSAGES.update({
    'variant_knowledge.sequence_frame': 'Аллельная рамка последовательности; смысл сопоставляется отдельно',
    'variant_knowledge.frame.protein_genotype': 'Белковые формы, сравнивавшиеся в исследовании',
    'variant_knowledge.frame.retained_variant_context_no_genomic_conversion': 'Сохранённый контекст варианта; без преобразования в геномные буквы',
    'variant_knowledge.frame.study_not_automatically_mapped_to_personal_forward_reading': 'Обозначения исследования; соответствие личному чтению прямой цепи не установлено',
    'variant_knowledge.frame.study_notation': 'Обозначения аллелей исследования',
    'variant_knowledge.frame.study_notation_NCBI_Build36_not_mapped_to_GRCh38': 'В работе использована NCBI Build 36; сопоставление с GRCh38 не выполнено',
    'variant_knowledge.frame.forward_genomic_GRCh38_exact_ClinVar_allele': 'Точный аллель ClinVar на прямой цепи, GRCh38',
    'variant_knowledge.frame.forward_genomic_GRCh38': 'Прямая цепь генома, GRCh38',
    'variant_knowledge.frame.unresolved': 'Ориентация аллелей не установлена',
    'variant_knowledge.frame.study_notation_not_mapped_to_GRCh38': 'Обозначения исследования не сопоставлены с GRCh38',
    'variant_knowledge.frame.source_study_notation_not_automatically_genomic_REF': 'Обозначения исследования не устанавливают геномный референсный аллель',
    'variant_knowledge.frame.combined_diplotype_required': 'Необходим совместный диплотип',
    'variant_knowledge.frame.study_minor_allele_not_resolved': 'Минорный аллель исследования не установлен',
    'variant_knowledge.frame.study_promoter_notation': 'Обозначение промоторного аллеля в работе',
    'variant_knowledge.frame.protein_allele_construct_not_observed_diploid_genotype': 'Экспериментальная белковая конструкция; не наблюдённый диплоидный генотип',
    'variant_knowledge.checks': 'Сопоставленные записи источников и даты',
    'variant_knowledge.check_scope.gene_identity': 'Идентичность гена',
    'variant_knowledge.check_scope.gene_identity_and_function': 'Идентичность и функция гена',
    'variant_knowledge.check_scope.gene_disease_validity_and_inheritance_not_variant_effect': 'Связь гена с заболеванием и наследование',
    'variant_knowledge.check_scope.bibliography_abstract_and_correction_status_not_fulltext_review': 'Запись публикации, отпечаток аннотации и исправления',
    'variant_knowledge.check_scope.rs_record_placements_not_allele_effect': 'Идентичность варианта и положение в последовательностях',
    'variant_knowledge.check_scope.exact_allele_and_condition_classification_not_personal_disease': 'Точный аллель и классификация для заболевания',
    'variant_knowledge.check_scope.exact_transcript_reference_and_features': 'Точная референсная последовательность транскрипта',
    'variant_knowledge.check_scope.allele_function': 'Функция аллеля',
    'variant_knowledge.check_scope.complete_diplotype_function': 'Функция полного диплотипа',
    'variant_knowledge.check_status.retained_witness': 'Сохранённый результат сопоставления',
    'variant_knowledge.check_status.current': 'Запись источника сопоставлена',
    'variant_knowledge.check_status.unavailable': 'Источник недоступен; прежняя запись сохранена',
})

MESSAGES.update({"genlab.type.pgx": 'Фармакогенетический контекст'})

MESSAGES.update({"variant_knowledge.unresolved_gene_assignment": 'Сохранённая запись не подтверждает принадлежность варианта гену. Ген из запроса не назначается изученной мишенью; эта запись не увеличивает подтверждённое покрытие эффектов генов.',
    'variant_knowledge.missing_direction': 'Для этого контекста не записано направление эффекта по конкретному исходу.',
    'variant_knowledge.missing_comparator': 'Для этого контекста не записана группа сравнения или сравниваемый генотип.',
    'variant_knowledge.missing_allele_frame': 'Не записаны ориентация аллелей, сборка или соответствие обозначениям исследования. Буквенный генотип нельзя сопоставить с этим эффектом.',
    'variant_knowledge.missing_sources': 'Источник, подтверждающий этот сохранённый контекст, не записан.',
})

MESSAGES["prs.validation.allele_orientation_unresolved"] = "Scholion проверил, какие аллели учитывает модель. Имеющихся подтверждений недостаточно для одного процентиля. От вас ничего не требуется."
MESSAGES["prs.orientation.coverage"] = "Однозначно учтены {positions}% позиций и {weights}% суммы абсолютных весов модели."
MESSAGES["prs.orientation.remaining"] = "Проверка источника оставила неопределённым вклад строк модели: {count}."
MESSAGES["prs.orientation.alternatives"] = "В позиции chr{chrom}:{pos} число копий изученного аллеля {allele} равно {forward} при одной ориентации и {reverse} при другой."
MESSAGES["prs.orientation.bounds"] = "При допустимых ориентациях сумма по прочитанным строкам лежит в пределах от {low} до {high} балла модели. Учтено строк: {measured} из {total}."
MESSAGES["prs.orientation.above"] = "Весь диапазон выше среднего балла референсной популяции."
MESSAGES["prs.orientation.below"] = "Весь диапазон ниже среднего балла референсной популяции."
MESSAGES["prs.orientation.spans"] = "В эти границы входит средний балл референсной популяции."
MESSAGES["prs.orientation.model_pair_unresolved"] = "Неоднозначная пара аллелей в самой модели: {count}."
MESSAGES["prs.orientation.observed_site_unresolved"] = "Неоднозначность при сопоставлении с чтением в этой позиции: {count}."
MESSAGES["prs.orientation.conflicting_reviews"] = "Противоречивые сведения источников: {count}."

MESSAGES.update({
    'gene_information.title': 'Что делает ген и в чём его значение',
    'gene_information.kind.FUNCTION': 'Функция',
    'gene_information.kind.DISEASE': 'Контекст заболеваний',
    'gene_information.kind.PATHWAY': 'Биологический путь',
    'gene_information.kind.TISSUE SPECIFICITY': 'Ткани',
    'gene_information.kind.SUBCELLULAR LOCATION': 'Расположение в клетке',
    'gene_information.more': 'Полные описания источников и биологический контекст',
    'gene_information.clinical': 'Связи гена с заболеваниями и наследование',
    'gene_information.clinical_scope': 'Связи на уровне гена, а не классификация этого варианта или диагноз. У каждого утверждения сохранена доказательность, включая ограниченные, спорные и опровергнутые связи. Наследование само по себе не определяет пенетрантность или эффект генотипа.',
    'gene_information.disease': 'Заболевание или признак',
    'gene_information.inheritance': 'Наследование',
    'gene_information.validity': 'Доказательность / запись',
    'gene_information.missing_function': 'Источниковое описание функции этого гена пока не сохранено. Установленная идентичность не заменяет объяснение функции.',
    'gene_information.no_clinical': 'В этом снимке источника не сохранены связи гена с заболеваниями. Это не свидетельство отсутствия клинического значения гена.',
    'gene_information.original': 'Оригинальный текст источника; этот импорт не означает повторной независимой проверки первичного исследования.',
})
MESSAGES["prs.comparison.opposite"] = "Модели этого признака дают разные результаты для одного генома. По {low_id} ваш балл ниже медианы группы {population} ({low}), а по {high_id} выше ({high}). У моделей разные наборы вариантов или их веса. Эти ранги показывают, насколько вывод зависит от выбора модели."
MESSAGES["prs.alternative.chosen"] = "В текущем отчёте используется {model}. Для основной модели {primary}: {reason}"
MESSAGES["prs.alternative.refresh"] = "Для {count} признаков доступны проверенные альтернативные модели. Пересчёт покажет, для каких из них на ваших данных получится подтвердить процентиль. Прежние ранги остаются в истории."
MESSAGES["prs.alternative.total"] = "Подтверждённых оценок по альтернативным моделям: {count}."
MESSAGES["prs.history.withheld"] = "Ранее отображалось {value} ({model}). Текущий результат не подтверждён, причина указана рядом."
MESSAGES["prs.history.reference_changed"] = 'Для этой модели обновлена популяционная шкала.'
MESSAGES["prs.history.model_current"] = 'Прежняя оценка {model} {old}; текущая оценка модели {current}.'
MESSAGES["prs.history.model_held"] = 'Прежняя оценка {model} {old}; текущая оценка удержана.'
MESSAGES["prs.history.same_model"] = "Ранее отображалось {value} ({model}). Текущий ранг получен после пересчёта по проверенным чтениям."
MESSAGES["prs.history.different_model"] = "{value} по модели {model}. У каждой модели своя шкала. Разница между ними не показывает изменение вашего здоровья."
MESSAGES["ingest.manual_retained"] = "  · {marker} ({date}) — ручная правка сохранена."
MESSAGES["ingest.manual_disagreement"] = "  · {marker} ({date}) — сохранена ручная правка {kept}. Результат из бланка {incoming}."
MESSAGES["ingest.same_content_moved"] = "  · {name} — этот бланк уже импортирован из прежней папки."
MESSAGES["genome_status.alignment"] = "Генотипирование из {kind} — {state}"
MESSAGES["genome_status.alignment_ready"] = "доступны все необходимые локальные файлы и инструменты"
MESSAGES["update.exit_before_upgrade"] = "Закройте Scholion и ассистенты, использующие эту установку. Затем запустите обновление в PowerShell командой `{command}`."

MESSAGES.update({
    "prs.compare.unsupported": "Модели нет в каталоге, у неё несколько исходов или нужны неподдерживаемые операции.",
    "prs.compare.bam_unavailable": "Для дочитывания нужны совместимые BAM, референс и образец.",
    "prs.compare.single": "Подтвердите исследовательский расчёт через just-prs. Возможна загрузка общедоступных файлов модели. Геном останется на компьютере.",
    "prs.compare.scored": "Исследовательский расчёт прошёл проверку шкалы. Клиническая польза не подтверждена.",
    "prs.compare.withheld": "Для этого образца и шкалы нет проверенного ранга.",
    "prs.catalog.results": "PGS Catalog · найденные модели",
    "prs.catalog.changes": "Проверьте отличия перед обновлением. Установленная версия сохранена.",
    "prs.catalog.history": "Сохранённые исследовательские расчёты",
    "prs.catalog.history_error": "Не удалось прочитать или сохранить историю.",
    "prs.catalog.invalid": "Проверьте запрос или подготовленные файлы каталога и контрольные суммы.",
    "prs.catalog.rollback": "Предложенная версия каталога старше установленной.",
    "prs.catalog.failed": "Расчёт прерван. Проверьте активный профиль и исходные данные.",
    "prs.catalog.running": "Идёт локальный расчёт…",
    "prs.catalog.stopped": "Остановлено",
    "prs.catalog.busy": "Расчёт уже запущен. Дождитесь его окончания.",
    "prs.catalog.select": "Проверить данные и шкалу",
    "prs.catalog.unsupported": "Только справка. Расчёт не поддерживается.",
    "prs.catalog.added": "Новые модели",
    "prs.catalog.removed": "Исчезнувшие модели",
    "prs.catalog.changed": "Изменившиеся описания",
    "prs.catalog.scales": "Изменившиеся сведения о шкалах",
    "prs.catalog.bam": "Разрешить дочитать недостающие позиции из соответствующего BAM",
    "prs.catalog.remember": "Сохранить в отдельной истории этого профиля",
    "prs.panel.explore": "Поиск моделей PGS",
    "prs.panel.pending": "Модели панели, ожидающие расчёта",
    "prs.panel.run": "Открыть расчёт панели",
    "prs.audit.catalog": "Полный каталог на {on} · всего моделей: {n}",
    "prs.audit.browse": "Показать все модели",
    "prs.audit.open": "Исследовательский каталог · всего моделей: {n}",
    "prs.audit.summary": "В проверке генома от {on} учтено моделей: {n}. Полная сумма получена для {full}, частичная — для {part}, без суммы — {none}. Это история расчёта. Для личного процентиля нужна также проверенная шкала сравнения.",
    "prs.audit.row": "Проверка от {on} · {state}",
    "prs.audit.complete_sum": "Получена полная сумма модели",
    "prs.audit.partial_sum": "Сумма получена по части позиций",
    "prs.audit.model_header_differs_from_declared": "Описание модели расходится с каталогом",
    "prs.audit.requires_specialized_genotyping": "Нужен специальный метод генотипирования",
    "prs.audit.unsupported_interactions": "Метод расчёта взаимодействий не поддерживается",
    "prs.audit.model_rows_differ_from_declared": "Число позиций расходится с описанием модели",
    "prs.audit.no_usable_calls": "Нет пригодных чтений",
    "prs.catalog.title": "Сверить по другой модели",
    "prs.catalog.more": "История и обновления каталога",
    "prs.catalog.details": "Сведения о модели и источниках",
    "prs.catalog.matches": "Показаны модели {from}–{to} из {total} найденных",
    "prs.catalog.empty": "Модели не найдены. Попробуйте другое название или PGS ID.",
    "prs.panel.unavailable": "Признаки без подтверждённой оценки",
    "prs.catalog.query": "Введите признак, заболевание или PGS ID",
    "prs.catalog.find": "Найти",
    "prs.catalog.next": "Далее",
    "prs.catalog.review": "Сравнить подготовленное обновление",
    "prs.catalog.stop": "Остановить расчёт",
    "prs.catalog.run": "Рассчитать выбранную модель",
    "prs.catalog.training": "Обучение",
    "prs.catalog.testing": "Проверка",
    "prs.catalog.sites": "Варианты",
    "prs.catalog.reference_current": "Обновлённая шкала 1000 Genomes: {matched}/{total} строк модели. Применимость к вам проверяется при расчёте.",
    "prs.catalog.reference_hold": "Недостаточное покрытие обновлённого референса 1000 Genomes или нет популяционной шкалы ({matched}/{total} строк модели).",
    "prs.catalog.reference_absent": "В проверенном снимке 1000 Genomes шкалы этой модели нет.",
    "prs.catalog.reference_excluded": "По проверке качества авторов эта шкала исключена ({matched}/{total} строк модели). Можно использовать отдельно подтверждённую шкалу при её наличии.",
    "prs.catalog.sex_reference_review": "Шкалы по полу ожидают проверки исправления псевдоаутосомных участков.",
    "prs.catalog.saved": "Добавлено в отдельную историю.",
    "prs.catalog.offline": "Подготовленная шкала just-prs · офлайн",
    "tool.sch_prs.param.search": "Поиск по признаку или идентификатору.",
    "tool.sch_prs.param.offset": "Смещение от начала выдачи, начиная с нуля.",
    "tool.sch_prs.param.explore": "Предпросмотр отдельной модели по ID.",
    "tool.sch_prs.param.bam": "Только при отдельном разрешении на дочитывание BAM.",
    "tool.sch_prs.param.remember": "Сохранить отдельную историю с разрешения пользователя.",
    "tool.sch_prs.param.history": "Показать историю расчётов этого профиля.",
    "tool.sch_prs.param.review_catalog": "Показать изменения подготовленного каталога.",
    "tool.sch_prs.param.background": "Запустить подтверждённый расчёт в фоне.",
    "tool.sch_prs.param.job": "Проверить выполнение по полученному ключу.",
    "tool.sch_prs.param.stop": "Остановить выбранный расчёт.",
    "prs.compare.limit": "Перцентиль показывает место в группе сравнения. По нему нельзя определить вероятность болезни. Многие модели обучены на европейских выборках и могут использовать общие данные. Усреднять ранги нельзя. Сохранённые оценки и Радар останутся прежними.",
    "prs.compare.unavailable": "Эта основная модель недоступна для выбранного профиля.",
    "prs.compare.no_pair": "Для этого исхода и группы нет подходящей проверенной альтернативы.",
    "prs.compare.sites_required": "Для сверки нужен подготовленный VCF позиций расчёта с подтверждёнными референсными чтениями.",
    "prs.compare.preview": "После подтверждения just-prs рассчитает пару локально. Недостающие общедоступные файлы могут загружаться по ID моделей. Геном останется на компьютере.",
    "prs.compare.compared": "Оба результата прошли технические проверки. Ранги могут различаться из-за набора вариантов, их весов и состава групп сравнения.",
    "prs.compare.incomplete": "Для сверки нужны два проверенных перцентиля. Ниже указано, что удалось рассчитать по каждой модели.",
    "prs.compare.insufficient": "Недостаточно подтверждённых чтений или не подтверждена надёжность шкалы.",
    "prs.compare.failed_model": "Не удалось проверить файл модели, исход или ответ just-prs.",
    "prs.compare.failed": "Сверка не завершена. Проверьте подготовленный VCF и установку just-prs.",
    "prs.compare.coverage": "Прочитано {used} из {total} · покрытие по весу {mass}%",
    "prs.compare.options": "Проверенные альтернативы",
    "prs.compare.open": "Сверить с другой моделью",
    "prs.compare.run": "Рассчитать эту пару",
    "prs.compare.busy": "Проверяем выбранные модели…",
    "prs.compare.primary": "Основная модель",
    "tool.sch_prs.param.compare": "ID основной модели из compare_primary. Без него читается сохранённый отчёт. Сначала покажите план.",
    "tool.sch_prs.param.alternative": "Один ID из предложенных в плане альтернатив для того же исхода.",
    "tool.sch_prs.param.confirm": "Передавайте true только после явного согласия пользователя на локальную сверку и загрузку общедоступных файлов моделей."
})

MESSAGES["prs.change.now"] = "Сейчас"

MESSAGES["prs.change.before"] = "Раньше"

MESSAGES["prs.change.why"] = "Почему эта модель"

MESSAGES["prs.change.comparison"] = "Сверка моделей"
MESSAGES["prs.change.rechecked"] = "Scholion повторно проверил расчёт. Для этого признака теперь доступен результат основной модели {model}. Используйте его при просмотре текущего отчёта."

MESSAGES["prs.validation.multiplicative_model"] = "В этой модели вклады вариантов перемножаются и нормируются по популяционной частоте. Процентиль, полученный сложением вкладов, отозван."
MESSAGES["prs.product.withdrawn"] = "Процентиль отозван"
MESSAGES["prs.validation.tg_effect_direction_conflict"] = "Scholion приостановил показ процентиля триглицеридов. Направление эффектов в этой версии расходится с исходным исследованием."
MESSAGES["prs.validation.lpa_score_specification_conflict"] = "Scholion приостановил показ процентиля липопротеина(а). Вес одного варианта расходится с таблицей авторов, а для другой позиции в файле модели не указан точный аллель."

MESSAGES["prs.comparison.aaa_two_high"] = "Группа сравнения — {group}. Две модели дают высокий балл, третья — низкий. По этим моделям единой оценки генетической предрасположенности к аневризме получить нельзя."
MESSAGES["prs.comparison.aaa_opposing"] = "Группа сравнения — {group}. Одни модели дают высокий балл, другие — низкий. По этим моделям единой оценки генетической предрасположенности к аневризме получить нельзя."
MESSAGES["prs.comparison.no_common_rank"] = "Модели расходятся"
MESSAGES["prs.comparison.opposite_tails"] = "Для одного генома в группе {population} получены противоположные оценки: {low_id} — {low}, {high_id} — {high}. Общий ранг по признаку определить нельзя. Каждую оценку можно посмотреть отдельно."
MESSAGES["prs.comparison.different_bands"] = "{low_id} даёт {low}, {high_id} — {high} в группе {population}. Выбор модели меняет категорию результата."
MESSAGES["prs.comparison.distinct_outcomes"] = "{low_id} ({low}) и {high_id} ({high}) описывают исход по-разному. Их оценки показаны отдельно для группы {population}."

MESSAGES["prs.comparison.separate_outcomes"] = "Разные исходы"

MESSAGES["prs.validation.alcohol_effect_direction_conflict"] = "Направление весов PGS003376 расходится с опубликованными эффектами на употребление алкоголя. Процентиль по этой модели отозван."

MESSAGES["prs.validation.ldl_effect_direction_conflict"] = "Направление весов PGS000061 расходится с опубликованными эффектами тех же аллелей на холестерин ЛПНП. Процентиль по этой модели отозван."

MESSAGES['prs.blocker.PGS000010'] = 'В двух источниках частота C в позиции rs216172 указана как 0,64 и 0,37. По этим данным нельзя выбрать цепь.'

MESSAGES['prs.blocker.PGS000035'] = 'Аллели исследования установлены. Для набора прочитанных позиций пока нет проверенной популяционной шкалы.'

MESSAGES['prs.blocker.PGS000040'] = 'В публикации Abraham семь позиций записаны в обозначениях генотипирующего чипа. В таблице отсутствуют сведения о том, какой цепи ДНК соответствуют эти буквы.'

MESSAGES['prs.blocker.PGS000059'] = 'Модель объединяет несколько исследований. Для двух оставшихся позиций частоты аллелей слишком близки к 50%, чтобы различить их по частоте.'

MESSAGES['prs.blocker.PGS000328'] = 'В таблице Reid часть маркеров заменена соседними. Для пяти позиций отсутствуют сведения об аллеле на конкретной цепи и сборке генома.'

MESSAGES['prs.blocker.PGS000809'] = 'Для трёх позиций с несколькими аллелями в источнике нельзя однозначно определить аллель сравнения и цепь.'

MESSAGES['prs.blocker.PGS000859'] = 'Для rs8096658 Aly и CKDGen указывают C. Частота 0,51 не позволяет различить цепи. При личном чтении C/G число копий одинаково, но у других людей в референсной группе оно зависит от выбора цепи.'

MESSAGES['prs.blocker.PGS001270'] = 'Два слагаемых модели требуют типирования HLA-A*02:01 и HLA-DRB5*01:01. Для вставки или делеции rs3217319 требуется чтение в тех же обозначениях, что у авторов.'

MESSAGES['prs.blocker.PGS001281'] = 'Три вставки или делеции — rs3832324, rs67841474 и rs34217442 — требуют проверки полного изменения последовательности. Чтения одной соседней буквы недостаточно.'

MESSAGES['prs.blocker.PGS001331'] = 'В модель входят HLA-DRB1*01:03 и вставки или делеции. Для их вклада нужны результат типирования HLA и чтения точных последовательностей вариантов.'

MESSAGES['prs.blocker.PGS002235'] = 'В таблице Kolin для rs6427194 и rs17490626 использованы разные соглашения о координатах. Однозначно привязать буквы к цепи пока не удалось.'

MESSAGES['prs.blocker.PGS004905'] = 'Для пяти позиций в опубликованных таблицах нет сопоставимой частоты аллеля или она слишком близка к частоте его пары.'

MESSAGES['prs.blocker.PGS004916'] = 'Для rs386000 опубликованная частота ближе к противоположному аллелю. Ещё три позиции неразличимы по частоте, а в доступной таблице MVP отсутствует знак коэффициента.'

MESSAGES['prs.blocker.PGS004930'] = 'Для 13 позиций обе цепи допускают те же буквы. Эффектный аллель совпадает с референсным лишь в 459 из 463 строк, поэтому переносить это правило на остальные позиции нельзя.'

MESSAGES['prs.blocker.reading'] = 'Сопоставлено {matched} из {total} позиций, на них приходится {weight}% суммарного веса модели.'

MESSAGES['prs.blocker.scale'] = 'Для этой суммы и популяции нет проверенной шкалы процентилей.'

MESSAGES['prs.blocker.threshold'] = 'Для подтверждения нужно прочитать не менее 90% позиций и покрыть не менее 90% веса.'

MESSAGES['prs.blocker.orientation'] = 'Для расчёта остаются неоднозначными строки модели ({count}).'

MESSAGES["prs.blocker.model_unavailable"] = "Файл этой модели был недоступен при сравнении."

MESSAGES["prs.blocker.trait_mismatch"] = "В файле модели указан другой признак."

MESSAGES["prs.blocker.calculation_unavailable"] = "Расчёт этой модели не завершился."

MESSAGES["prs.validation.reference_coverage_invalid"] = "В референсной выборке число учтённых позиций расходится с моделью. До проверки шкалы процентиль отозван."
MESSAGES["prs.validation.reference_quality_excluded"] = "Проверка качества авторов исключает популяционную шкалу этой модели. Требуется отдельно подтверждённая шкала."
MESSAGES["prs.blocker.reference_counts"] = "В референсной шкале учтено {matched} позиций при {total} в модели. Для подтверждённого процентиля нужна проверенная шкала с достаточным покрытием."

MESSAGES["prs.validation.catalogue_orientation"] = "Не удалось однозначно установить ориентацию аллелей по источникам. Модель временно исключена до уточнения."
MESSAGES["web.prs.unavailable"] = "Рассчитать не удалось"
MESSAGES["web.prs.technical"] = "Подробности расчёта и сверки моделей"
MESSAGES["web.prs.paused"] = "Модели на перепроверке"
MESSAGES["web.prs.not_selected"] = "Модель не выбрана"
MESSAGES["web.prs.reads_short"] = "Недостаточно надёжных чтений для расчёта"

MESSAGES["prs.panel.male_waist"] = "Для окружности талии показан результат модели, разработанной на мужчинах."

MESSAGES["prs.panel.relative_above"] = "Генетическая предрасположенность выше медианы группы сравнения. Показан процентиль выбранной модели."

MESSAGES["prs.panel.relative_below"] = "По основной модели заболевания генетическая предрасположенность ниже медианы группы сравнения."

MESSAGES["prs.panel.insulin_component"] = "Компонент инсулинорезистентности"

MESSAGES["ingest.incompatible_unit"] = "У {marker} отсутствует или не подходит единица измерения. Проверьте исходную строку и единицу прежних записей перед импортом."
MESSAGES["archive.reason.incompatible_unit"] = "Для индекса и концентрации нужны разные единицы измерения."
MESSAGES["archive.reason.profile_conflict"] = "Не удалось сопоставить строки с текущим профилем."
MESSAGES["ingest.column_state"] = "Результат сверки"
MESSAGES["ingest.review_identity"] = "{marker}, {date}. Возможное совпадение с прежней записью «{prior}». Сверьте материал и название анализа с бланком. Прежняя запись и её источник сохранены, вторая запись не добавлена."
MESSAGES["ingest.batch_conflict"] = "{marker}, {date}. В бланках расходятся результаты или интервалы для одного забора. Показатель оставлен без изменений. Сверьте исходные строки."
MESSAGES["ingest.preview"] = "Проверка перед импортом. Ничего не записано."
MESSAGES["ingest.apply"] = "Применить проверенные изменения"
MESSAGES["ingest.force_review"] = "Перепроверить все файлы"
MESSAGES["ingest.compare"] = "Новых {new} · совпадений {same} · изменений {changed} · сохранённых ручных значений {manual}"
MESSAGES["ingest.review_other"] = "Другие результаты для проверки — {observations}. Измерения тела — {metrics}."
MESSAGES["ingest.current"] = "В профиле"
MESSAGES["ingest.proposed"] = "В бланке"
MESSAGES["ingest.change.new"] = "Новое"
MESSAGES["ingest.change.same"] = "Совпадает"
MESSAGES["ingest.intermediate"] = "Другие результаты в этой партии"
MESSAGES["ingest.change.changed"] = "Изменение"
MESSAGES["ingest.change.manual"] = "Сохраним ручное значение"
MESSAGES["ingest.review_count"] = "Сохранено ручных значений {kept} · расхождений {different} · требуют проверки {review}"
MESSAGES["ingest.review_failed"] = "Предпросмотр не завершён. Проверьте папку в разделе «Анализы»."
MESSAGES["tool.sch_ingest_labs.param.dry_run"] = "Сравнить бланки с профилем без записи. Подробности доступны в локальном приложении."
MESSAGES["tool.sch_ingest_labs.param.approve"] = "Применить проверенное сравнение по его коду с той же папкой и значением force."
MESSAGES["prs.catalog.reference_independent"] = "Независимо воспроизведённая шкала для {populations}, {builds}. При расчёте проверяются точный файл весов и полнота чтения."
MESSAGES["prs.independent_empirical"] = "Перцентиль рассчитан по наблюдаемому распределению с учётом совпадающих значений."
MESSAGES["prs.independent_product"] = "Балл рассчитан как логарифм опубликованного нормированного произведения вкладов генотипов."

MESSAGES['prs.range.span'] = '{low}–{high}'
MESSAGES['prs.range.definition'] = 'Наблюдаемый разброс оценок выбранных моделей. Каждый процентиль относится к своей модели.'
MESSAGES['prs.range.single'] = 'Одна проверенная модель. Сравнение пока недоступно.'
MESSAGES['prs.range.unavailable'] = 'Пока нет проверенного результата основной модели.'
MESSAGES['prs.range.distinct_outcomes'] = 'Разные исходы, отдельные оценки'
MESSAGES['prs.range.count'] = 'Проверено {available} из {planned} выбранных моделей'
MESSAGES['prs.range.main'] = 'Основная модель'
MESSAGES['prs.range.research'] = 'Дополнительные исследования и история'
MESSAGES['prs.range.pending'] = 'Требуется проверка'
MESSAGES['prs.range.evidence'] = 'Научные основания и источники моделей'
MESSAGES['prs.range.publications'] = 'Публикаций-источников: {count}'

MESSAGES["prs.range.family_conflict"] = 'Эквивалентные модели дали разные процентили. Общий результат требует сверки референсных шкал.'

MESSAGES["prs.range.subset_research"] = 'Независимая исследовательская оценка по подмножеству: {estimate}; {called}/{total} исходных строк, {samples} участников референса. Полная клиническая модель требует отдельной проверки.'
MESSAGES["prs.range.subset_insufficient"] = 'Недостаточное покрытие независимого исследовательского подмножества: {called}/{total} исходных строк.'

# Condition-bound loss of function evidence.
MESSAGES.update({
    'pvs1.title': 'Доказательства потери функции (PVS1)',
    'pvs1.applied': 'Проверенный экспертами критерий: {criterion}. Это одно основание для указанного заболевания.',
    'pvs1.identity_unconfirmed': 'Для оценки PVS1 нужны точный геномный аллель и сборка.',
    'pvs1.gene_disease_unreviewed': 'В доступном реестре нет проверенного механизма для связи этого гена и заболевания.',
    'pvs1.gene_disease_unconfirmed': 'Связь гена и заболевания недостаточно подтверждена для PVS1.',
    'pvs1.lof_unconfirmed': 'Для этого заболевания не установлена утрата функции как механизм.',
    'pvs1.transcript_unconfirmed': 'Клинически значимый транскрипт не установлен.',
    'pvs1.transcript_conflict': 'Транскрипт отличается от проверенного экспертами.',
    'pvs1.evidence_missing': 'Для критерия нужны версионированный источник и правило.',
    'pvs1.exon_unconfirmed': 'Функциональная значимость затронутого экзона не установлена.',
    'pvs1.compensated': 'Доступные данные подтверждают компенсацию молекулярного эффекта.',
    'pvs1.rescue_unresolved': 'Неясно, насколько сохраняется образование нормальной РНК или белков.',
    'pvs1.molecular_effect_unresolved': 'Проверенный молекулярный эффект не позволяет присвоить уровень по доступному правилу.',
    'pvs1.expert_rule_conflict': 'Молекулярные данные и экспертная оценка расходятся; критерий не присваивается.',
    'pvs1.allele_unreviewed': 'Для этого аллеля нет проверенных данных PVS1 на уровне транскрипта в доступном реестре.',
    'pvs1.condition_unresolved': 'Однозначное сопоставление с проверенным заболеванием невозможно.',
})

MESSAGES.update({'acmg.standard.condition_review': 'Заболевание, наследование или классификацию не удалось достаточно точно сопоставить с выбранным стандартом.', 'acmg.standard.active': 'Выбранный стандарт: {standard}'})

MESSAGES.update({
    'mt.sample.summary': 'Образец: {material}; забор: {collected}; обработка: {processed}.',
    'mt.sample.detail': 'Сборка выравнивания: {assembly}; версия метода: {method}.',
    'mt.sample.material': 'Материал образца',
    'mt.sample.date': 'Дата забора (ГГГГ-ММ-ДД или ГГГГ-ММ; если неизвестна, оставьте пустой)',
    'mt.sample.passport': 'Паспорт образца',
    'mt.unknown': 'Неизвестно',
    'mt.material.unknown': 'Неизвестен',
    'mt.material.blood': 'Кровь',
    'mt.material.saliva': 'Слюна',
    'mt.material.buccal': 'Буккальный мазок',
    'mt.material.muscle': 'Мышечная ткань',
    'mt.material.urine': 'Моча',
    'mt.material.other': 'Другой материал',
    'mt.history.summary': 'Записано образцов по выравниванию: {samples}; версий обработки: {revisions}.',
    'mt.history.title': 'История наблюдений',
    'mt.compare.withheld': 'Сравнение недоступно',
    'mt.compare.sample_unknown': 'не установлена идентичность образца',
    'mt.compare.same_sample': 'повторная обработка того же выравнивания, не новый образец',
    'mt.compare.material_unknown': 'материал неизвестен',
    'mt.compare.material_differs': 'разные материалы',
    'mt.compare.date_unknown': 'дата забора неизвестна',
    'mt.compare.date_order_unestablished': 'порядок дат забора не установлен',
    'mt.compare.reference_unverified': 'референс не подтверждён или различается',
    'mt.compare.assembly_unverified': 'сборка выравнивания неизвестна или различается',
    'mt.compare.method_differs': 'методы различаются; повторите оба расчёта одним проверенным методом',
    'mt.compare.no_comparable_alleles': 'нет точных аллелей с достаточным чтением в обоих образцах',
    'mt.compare.fraction': '{variant}: доля чтений {before} → {after} в ДНК образца.',
    'mt.origin.unverified': 'Биологическое происхождение отдельно не подтверждено: ядерные копии митохондриальной ДНК и примесь не исключены. Совпадение алгоритмов на одной библиотеке не является независимым лабораторным подтверждением.',
    'mt.research.unavailable': 'Исследовательские показатели не рассчитаны: ядерная глубина, NUMT, примесь и калибровка для этого анализа не проверены.',
    'mt.match.matched': 'В ClinVar найден точный аллель.',
    'mt.match.not_recorded': 'В локальной базе не найдена аннотация точного аллеля.',
    'mt.match.ambiguous_records': 'Несколько локальных записей ClinVar требуют проверки.',
    'mt.match.unavailable': 'Аннотация точного аллеля не проверена.',
    'mt.match.not_assessed': 'Клиническая аннотация этой технической вставки/делеции не оценена.',
    'mt.annotation.review.current': 'Локальная аннотация проверена в пределах трёх календарных месяцев.',
    'mt.annotation.review.due': 'Нужна проверка локальной аннотации: с её проверки прошло больше трёх календарных месяцев.',
    'mt.annotation.review.date_unknown': 'Дата проверки локальной аннотации неизвестна. Проверьте источник перед использованием.',
    'mt.status.invalid_sample': 'Неверно указан материал или дата забора. Укажите материал и точный день или месяц либо оставьте дату пустой.',
    'tool.sch_mitochondria.param.sample_material': 'Материал выбранного образца, явно указанный человеком (blood, saliva, buccal, muscle, urine, other или unknown).',
    'tool.sch_mitochondria.param.sample_date': 'Дата забора, указанная человеком (ГГГГ-ММ или ГГГГ-ММ-ДД); пустая строка убирает неподтверждённую дату.',
})

MESSAGES.update({'y.title': 'Гаплогруппа по отцовской линии',
 'y.status.ready': 'Всё готово к локальному анализу.',
 'y.status.needs_data': 'Не загружены общедоступное Y-дерево и таблица маркеров.',
 'y.status.data_mismatch': 'Исходные файлы не соответствуют проверенной версии.',
 'y.status.offline': 'Общедоступная база недоступна в автономном режиме.',
 'y.status.download_failed': 'Загрузить общедоступную базу не удалось.',
 'y.status.needs_bam': 'Подключи BAM или CRAM.',
 'y.status.needs_index': 'Подключи индекс BAM или CRAM.',
 'y.status.needs_reference': 'Подключи соответствующий индексированный референс генома.',
 'y.status.needs_tools': 'Требуется локальный пакет pysam.',
 'y.status.source_mismatch': 'Не удалось подтвердить образец или референс.',
 'y.status.source_changed': 'Исходные данные изменились во время анализа. Прежний результат сохранён.',
 'y.status.unreadable': 'Не удалось прочитать данные выравнивания или исходные файлы.',
 'y.status.running': 'Локальное чтение Y-хромосомы.',
 'y.status.no_y_reads': 'В данных выравнивания нет Y-хромосомы.',
 'y.status.cancelled': 'Анализ отменён.',
 'y.status.analyzed': 'Результат сохранён в этом профиле.',
 'y.placement.classified': 'Подтверждённая по маркерам Y-гаплогруппа',
 'y.placement.partial': 'Подтверждена только более общая Y-гаплогруппа',
 'y.placement.ambiguous': 'Маркеры противоречат друг другу. Гаплогруппа не определена.',
 'y.placement.insufficient_coverage': 'Недостаточно качественных чтений маркеров.',
 'y.placement.unlinked_markers': 'Маркеры с производным аллелем находятся в несвязанной части дерева. Гаплогруппа '
                                 'не определена.',
 'y.reference.md5': 'Контрольная сумма Y-референса совпадает с BAM/CRAM',
 'y.reference.lengths_and_marker_reference': 'Сборка проверена по длинам хромосом и аллелям маркеров. В BAM/CRAM '
                                             'нет контрольной суммы Y.',
 'y.quality': '{markers} маркеров · производных {derived} · предковых {ancestral} · неоднозначных {uncertain} · '
              'не прочитано {not_read} · расхождение с референсом {reference_mismatch}',
 'y.limit.lineage': 'Y-гаплогруппа описывает одну отцовскую линию. Она не определяет риск заболеваний и всё '
                    'происхождение человека.',
 'y.limit.resolution': 'Точность ограничена проверенными маркерами выбранной версии дерева. Непрочитанные маркеры '
                       'остаются неизвестными.',
 'y.stale': 'Есть прежний результат Y-анализа. Требуется пересчёт для выбранных исходных данных.',
 'y.prepare': 'Загрузить общедоступную базу YFull',
 'y.prepare_confirm': 'Загрузить фиксированную версию базы YFull (около 28 МБ)? Загружаются только общедоступные '
                      'файлы.',
 'y.run': 'Определить Y-гаплогруппу',
 'y.run_confirm': 'Прочитать выбранный BAM/CRAM локально и сохранить Y-гаплогруппу в этом профиле?',
 'y.sources': 'Источники дерева и маркеров',
 'y.cancel': 'Отменить',
 'tool.sch_y_lineage.title': 'Отцовская линия Y',
 'tool.sch_y_lineage.description': 'Просмотреть локальную Y-гаплогруппу или выполнить анализ по явному согласию. '
                                   'Подготовка общедоступной базы требует отдельного согласия. Без медицинской '
                                   'интерпретации.',
 'tool.sch_y_lineage.param.confirm': 'True только после явного согласия на эту операцию.',
 'tool.sch_y_lineage.param.cancel': 'Отменить текущий локальный анализ.',
 'tool.sch_y_lineage.param.prepare_data': 'При подтверждении загружает только проверенную общедоступную базу '
                                          'YFull.'})

MESSAGES.update({'mt.overview.title': 'Что известно по вашим данным', 'mt.overview.counts': 'Вариантов в отчёте: {total} · поддержанных чтением: {supported} · требующих уточнения: {uncertain} · для обсуждения с врачом по ClinVar: {clinical_review} · со справочным контекстом Scholion: {curated_context}.', 'mt.overview.context_labs': 'Имеющиеся лабораторные наблюдения', 'mt.overview.context_note': 'Эти измерения дают контекст для оценки обмена веществ и тканей. Сами по себе они не измеряют функцию митохондрий.', 'mt.overview.no_labs': 'В профиле пока нет этих лабораторных наблюдений.', 'mt.overview.older': 'более раннее наблюдение', 'mt.overview.action': 'Анализ образца и обновление данных', 'mt.overview.technical': 'Паспорт, качество и история', 'mt.overview.variants_detail': 'Все чтения мтДНК', 'mt.overview.clinical_context': 'Варианты с изученной клинической связью', 'mt.overview.unconfirmed': 'Биологическое и клиническое значение'})

MESSAGES.update({'y.explain.classified': 'По прочитанным маркерам ваша отцовская линия относится к ветви {name}.', 'y.explain.partial': 'По прочитанным маркерам установлена общая ветвь {name}. Более узкую подветвь ещё требуется уточнить.', 'y.explain.ambiguous': 'Пока нельзя однозначно определить отцовскую линию: прочитанные маркеры поддерживают несовместимые ветви дерева.', 'y.explain.insufficient_coverage': 'Пока недостаточно информативных маркеров для определения отцовской ветви.', 'y.explain.unlinked_markers': 'Часть обнаруженных маркеров не соединена с основным деревом. Отцовская ветвь пока не установлена.', 'y.explain.coverage': 'Уверенно прочитано {read} из {total} позиций дерева. Ещё {uncertain} неоднозначны, {not_read} не прочитаны с нужным качеством, {mismatch} не совпали с референсом.', 'y.explain.recompute': 'Запустите уточнённый расчёт: Scholion проверит, какие ветви поддержаны маркерами, и покажет противоречащие им чтения.', 'y.explain.review': 'Ниже показаны наиболее согласованные ветви для дальнейшей сверки. Их порядок основан на числе согласующихся и противоречащих чтений, без присвоения вероятности происхождения.', 'y.explain.resolved': 'Цепочка ветвей и маркеры, на которых основан вывод, приведены ниже.', 'y.explain.candidate_title': 'Возможные ветви для проверки', 'y.explain.candidate': '{name} · поддерживают ветвь {supporting} маркеров (из них {terminal_supporting} на самой подветви); противоречат на пути {ancestral_conflicts}; производных маркеров в других ветвях {derived_elsewhere}.', 'y.explain.technical': 'Обоснование и технические данные', 'y.explain.path': 'Путь по дереву', 'y.explain.open': 'Открыть результат отцовской линии', 'y.explain.rerun': 'Уточнить результат'})

MESSAGES["web.longevity.personalized_count"] = 'Позиций с проверенным личным чтением и курируемой интерпретацией: {count} (отдельно от карточки APOE).'

MESSAGES.update({"web.longevity.stat_checked": 'позиций каталога с сохранённым генотипом', "web.longevity.stat_genes": 'генов в записях каталога'})

MESSAGES.update({'screen.classes_header': 'Выберите группу заболеваний. Число рядом с ней — количество генов в проверяемом списке.', 'screen.guide.purpose': 'Этот раздел проверяет наследственные варианты из выбранного списка медицински значимых генов. Например, можно отдельно посмотреть сердечно-сосудистые или онкологические заболевания.', 'screen.guide.use': 'Выберите группу. Вверху появятся итог проверки и число генов, для которых есть достаточное чтение. Ниже можно открыть карточки отдельных генов и связанные Системы организма.', 'screen.guide.result': 'Находки, требующие врачебной оценки, и участки с недостаточным чтением важно рассматривать отдельно. Для непрочитанных участков можно выгрузить список для лаборатории.', 'screen.guide.limits': 'Отсутствие значимых находок уменьшает число вопросов по проверенному списку. При этом генетические причины за его пределами и другие причины заболеваний остаются открытыми.', 'screen.guide.standard': 'Выбранный стандарт: {name}. Его можно изменить на вкладке ClinVar.', 'screen.guide.counts': 'Находок по стандарту: {findings}. Достаточное чтение подтверждено для {read} из {total} генов списка.', 'screen.guide.related_systems': 'Связанные Системы организма', 'screen.guide.system_link': '{name} · общих генов: {count}', 'screen.guide.unmapped': 'У {count} генов в этом списке пока нет отдельной связи с Системой организма; их карточки доступны ниже.', 'screen.guide.related': 'Наследственный скрининг по классу заболеваний', 'screen.guide.scan_action': 'Открыть проверку вторичных находок в ClinVar', 'web.clinvar.repair_action': 'Открыть обновление ClinVar в источниках'})

MESSAGES["y.explain.no_candidates"] = 'Пока недостаточно согласованных маркеров, чтобы выделить кандидатную ветвь. Проверьте качество чтения Y-хромосомы.'

MESSAGES.update({'screen.cardiac_membership': 'Ген включён в кардиологический раздел опубликованного стандарта ({standards}). Эта принадлежность относится к наследственному скринингу.', 'screen.system.screening_oncology': 'Наследственная онкология', 'screen.system.screening_metabolic': 'Наследственные заболевания обмена', 'screen.system.screening_other': 'Другие наследственные заболевания', 'screen.system.screening_metabolic_other': 'Наследственные метаболические и другие заболевания', 'screen.system.primary': 'Основная Система: {name} · генов в полном списке: {count}', 'screen.system.no_score': 'Группа включает наследственные заболевания разных органов. Для неё показывается скрининг по выбранному стандарту, без общего балла здоровья на Радаре.', 'screen.system.panel_count': 'Генов скрининга: {count}', 'screen.system.open_genome': 'Открыть тот же скрининг в разделе Геном', 'screen.system.title': 'Генетический скрининг этой Системы', 'screen.system.full_list': 'Все гены скрининга', 'screen.system.additional': 'Другие связанные Системы организма', 'screen.system.other_organ_links': 'У {count} генов пока нет отдельной органной связи. Все они включены в основную панель скрининга.'})

MESSAGES["screen.system.genes_label"] = 'генов скрининга'

MESSAGES["screen.system.section"] = 'Наследственный скрининг по заболеваниям'

MESSAGES['web.gene_card.screen_gene'] = 'Проверенный ген'

MESSAGES['web.gene_card.screen_coverage'] = 'Покрытие при глубине от 10×: {pct} %'
MESSAGES['web.gene_card.screen_coverage_20'] = 'Покрытие при глубине от 20×: {pct} %'

MESSAGES.update({'mt.combined_title': 'Митохондрии и происхождение', 'mt.combined_intro': 'Здесь собраны сведения о митохондриальной ДНК и две прямые линии происхождения — материнская и отцовская.', 'mt.overview.review_found': 'Вариантов, отмеченных для обсуждения с врачом-генетиком: {n}.', 'mt.overview.review_none': 'В проверенных вариантах с доступной классификацией ClinVar нет находок, отмеченных для обсуждения с врачом-генетиком.', 'mt.overview.review_unknown': 'Проверка по ClinVar пока недоступна.', 'mt.overview.unannotated': 'Подтверждённых чтений без найденной клинической классификации: {n}. Их значение пока не определено.', 'mt.overview.read_fraction': 'Доля чтений с вариантом: {fraction}', 'mt.overview.no_classification': 'В локальной версии ClinVar клиническая классификация не найдена.', 'mt.overview.classification_unavailable': 'Клиническая классификация пока недоступна.', 'mt.overview.no_supported': 'Подтверждённых чтений вариантов в отчёте пока нет.', 'y.explain.leading': 'Предварительная отцовская ветвь: {name}. Требуется уточнение.', 'web.gene_card.expand': 'Подробнее о гене и чтении', 'web.gene_card.collapse': 'Свернуть подробности', 'web.gene_card.reading_technical': 'Твоё чтение · подробности'})

MESSAGES['mt.overview.counts'] = 'В отчёте {total} вариантов мтДНК. Подтверждены чтением: {supported}. Требуют уточнения: {uncertain}.'

MESSAGES.update({'web.gene_card.screen_gene': 'Ген скрининга', 'screen.why.scan_not_run': 'Скрининг ещё не выполнен для этого профиля.', 'web.gene_card.screen_state.unknown': 'Результат скрининга пока недоступен'})

MESSAGES['recompute.progress.left'] = 'в текущем этапе осталось около {time}'

MESSAGES['prs.recompute.input_changed_during'] = 'Исходный геном изменился во время пересчёта. Повторите расчёт с выбранным файлом.'

MESSAGES["prs.recompute.chromosomes"] = 'Дочитывание позиций из BAM, одновременно {workers} хромосомы'

MESSAGES.update({
    'prs.range.excluded': 'Остальные модели ({count}): {reasons}.',
    'prs.range.excluded.model': '{count} — не удалось подтвердить модель или её шкалу',
    'prs.range.excluded.reading': '{count} — недостаточно данных генома',
    'prs.range.excluded.pending': '{count} — проверка ещё не завершена',
    'gene.reading.variant_alleles': 'В VCF найдено позиций с отличиями: {sites}, альтернативных аллелей: {n}.',
    'gene.reading.explicit_reference': 'Отдельных референсных записей: {ref}.',
    'gene.reading.variant_file_reference': 'В этом участке отдельные референсные записи отсутствуют. VCF обычно хранит только отличия.',
    'gene.reading.coverage_unknown': 'Покрытие участка по BAM ещё не измерено.',
    'gene.reading.region_depth': 'По BAM прочитано {pct1}% оснований гена, с глубиной от 10× — {pct10}%.',
    'gene.reading.check_coverage': 'Проверить покрытие и варианты участка',
    'prs.range.count': 'Подтверждённых оценок: {available} из {planned} выбранных моделей',
})

MESSAGES.update({
    'prs.range.results_count': 'Подтверждённых оценок: {count}',
    'web.prs.stat_calculated_models': 'рассчитанных моделей',
    'prs.panel.no_applicable_results': 'Пока нет подтверждённых оценок. Модели доступны через поиск.',
    'prs.panel.calculated_summary': 'Признаки: {traits} · рассчитанные модели: {models}',
    'gene.reading.coding_variants': 'Из них позиций в кодирующей части выбранного транскрипта: {count}.',
    'gene.reading.no_coding_variants': 'Среди найденных отличий нет вариантов в кодирующей части выбранного транскрипта.',
})

MESSAGES["system.polygenic.calculated_line"] = 'Признаков с рассчитанными оценками: {scored} · заметно выше среднего: {high}'

MESSAGES.update({
    'meaning.catalogue.observed': 'Генотип {genotype}: аллель {allele} найден (копий: {copies}). {claim}',
    'meaning.catalogue.absent': 'Генотип {genotype}: аллель {allele} в этой позиции не найден. {claim}',
    'meaning.catalogue.clinical_limit': 'Клиническая классификация относится к указанному варианту. Для оценки заболевания учитываются наследование и другие варианты.',
    'meaning.catalogue.research_limit': 'Связь наблюдалась в исследованной группе; по одному генотипу величину индивидуального эффекта установить нельзя.',
})

MESSAGES.update({
    'thematic.annotation.clinical_limited': 'ClinVar · ограниченная проверка',
    'thematic.annotation.limited_scope': 'Для этого состояния классификацию с критериями представил один заявитель ClinVar (одна звезда).',
    'science.scope.variant_catalogue_review': 'Проверка вариантов гена',
})

MESSAGES.update({
    'thematic.annotation.functional_assay': 'Функциональный эксперимент',
    'thematic.annotation.functional_scope': 'Результат эксперимента с конкретным аллелем или белком.',
    'thematic.annotation.scope_male': 'Исследованный признак относится к мужской когорте.',
    'thematic.annotation.scope_female': 'Исследованный признак относится к женской когорте.',
    'meaning.catalogue.functional_limit': 'Эффект измерен в экспериментальной модели; активность белка в организме человека по этому генотипу не измерена.',
})
