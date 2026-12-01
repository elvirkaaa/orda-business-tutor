import os, re
import joblib
import pandas as pd
import streamlit as st

UNI = "Orda Business"
ARTIFACTS_DIR = "model_artifacts"
MODEL_PATH = os.path.join(ARTIFACTS_DIR, "model.pkl")
SCORED_PATH = os.path.join(ARTIFACTS_DIR, "scored_students.csv")

CATALOG = {
    "💸 Финансы": {
        "md_file": "finance.md",
        "cases": {
            "Кейс 1: Оценка проекта и NPV": {
                "С чего начать анализ денежных потоков в задаче на NPV?": (
                    "Чтобы оценить проект через NPV, важно разделить стартовые вложения (t=0) и будущие притоки/оттоки по периодам:\n"
                    "1. Выпиши единовременные инвестиции в начале и ожидаемые чистые денежные потоки по шагам времени.\n"
                    "2. Проверь, в одной ли валюте и одном ли временном шаге заданы все цифры.\n"
                    "3. Сформулируй, какой поток идёт с плюсом, а какой — с минусом, прежде чем применять формулу дисконтирования."
                ),
                "Как ставка дисконтирования влияет на решение по проекту?": (
                    "Ставка дисконтирования показывает альтернативную доходность и риск капитала:\n"
                    "1. Чем выше ставка дисконтирования, тем сильнее «сжимаются» будущие денежные потоки при приведении к сегодняшнему дню.\n"
                    "2. Проекты с отложенной отдачей чувствительнее к росту ставки, чем проекты с быстрым возвратом денег.\n"
                    "3. Прикинь: если ставку поднять на несколько пунктов, знак NPV поменяется или останется положительным?"
                ),
                "Проверь логику: если NPV положительный, проект всегда берём в работу?": (
                    "Положительный NPV — сильный финансовый сигнал, но одного показателя обычно недостаточно:\n"
                    "1. Какой бюджет требуется на старте и хватает ли у компании денег до выхода в плюс (кассовые разрывы)?\n"
                    "2. Насколько реалистичны заложенные прогнозы продаж и ставка дисконтирования?\n"
                    "3. Какие нефинансовые ограничения или риски есть у проекта в твоём кейсе?"
                ),
                "Дай 2 вопроса для самопроверки по расчёту NPV": (
                    "Попробуй ответить на два вопроса, чтобы проверить понимание темы:\n"
                    "1. Почему деньги через два года в расчёте NPV весят меньше, чем деньги сегодня?\n"
                    "2. Что означает ситуация, когда NPV равен нулю при выбранной ставке дисконтирования?"
                ),
            },
            "Кейс 2: Юнит-экономика и точка безубыточности": {
                "Какие переменные и постоянные расходы обычно упускают в расчётах?": (
                    "На практике чаще всего забывают расходы, которые не привязаны напрямую к одной продаже или проявляются не сразу:\n"
                    "1. Раздели затраты на те, что растут с каждым клиентом/заказом (переменные), и те, что почти не меняются от объёма (постоянные).\n"
                    "2. Проверь, учтены ли скидки, возвраты, комиссии платёжных систем и оплата сопровождения.\n"
                    "3. Назови один расход из своего кейса, который легко случайно отнести не в ту группу."
                ),
                "С какого шага лучше считать точку безубыточности для онлайн-курса?": (
                    "Точка безубыточности показывает, сколько продаж нужно, чтобы покрыть затраты и выйти в ноль:\n"
                    "1. Сначала посчитай маржинальную прибыль с одной продажи (цена минус переменные расходы на единицу).\n"
                    "2. Затем соотнеси постоянные расходы периода с этой маржой на единицу.\n"
                    "3. Какие данные тебе нужно уточнить в условии задачи, чтобы сделать первый расчёт?"
                ),
                "Что означает рост CAC при неизменном LTV?": (
                    "Если стоимость привлечения клиента (CAC) растёт, а ценность клиента за всё время (LTV) не меняется, экономика привлечения становится жёстче:\n"
                    "1. Маржа на привлечённого клиента сокращается, а срок окупаемости CAC увеличивается.\n"
                    "2. Если CAC приблизится к LTV или превысит его, масштабирование рекламы начнёт приносить убыток.\n"
                    "3. Как ты проверишь: это временный всплеск цены клика или ухудшение качества лидов?"
                ),
                "Дай 2 вопроса для самопроверки по юнит-экономике": (
                    "Проверь себя по двум ключевым вопросам:\n"
                    "1. Как изменится точка безубыточности, если вырастут постоянные расходы, а маржа с продажи останется прежней?\n"
                    "2. Почему высокий LTV сам по себе не спасает проект, если CAC растёт быстрее маржи?"
                ),
            },
        },
    },
    "🧭 Менеджмент": {
        "md_file": "management.md",
        "cases": {
            "Кейс 1: Перегрузка команды и приоритеты": {
                "Как разделить задачи по срочности и влиянию на результат?": (
                    "Чтобы не тушить пожары вместо главного, полезно развести срочное и важное:\n"
                    "1. Выпиши все текущие задачи команды и отметь, какие из них напрямую влияют на ключевой результат.\n"
                    "2. Отдели задачи с жёстким внешним дедлайном от тех, где срочность кажущаяся.\n"
                    "3. Какие 1–2 задачи стоит оставить в фокусе на ближайший спринт или неделю?"
                ),
                "С чего начать разбор узкого места в процессе команды?": (
                    "Узкое место — это этап, где скапливается очередь и тормозится весь поток работы:\n"
                    "1. Проследи путь задачи от постановки до сдачи и посмотри, где она дольше всего лежит без движения.\n"
                    "2. Проверь, не зависит ли этот этап от одного перегруженного человека или ручного согласования.\n"
                    "3. Какую гипотезу улучшения ты бы проверил первой?"
                ),
                "Как поставить понятную цель без микроменеджмента?": (
                    "Чёткая цель задаёт направление и критерии готовности, оставляя исполнителю пространство для решений:\n"
                    "1. Сформулируй ожидаемый результат и критерий успеха, а не список мелких действий.\n"
                    "2. Договорись о контрольных точках проверки прогресса заранее.\n"
                    "3. Где в твоём примере руководитель чаще всего вмешивается лишний раз?"
                ),
                "Дай 2 вопроса для самопроверки по приоритизации": (
                    "Ответь на два вопроса для самопроверки:\n"
                    "1. В чём разница между срочной задачей и задачей с высоким влиянием на результат?\n"
                    "2. Какой признак показывает, что команда взяла в работу слишком много задач одновременно?"
                ),
            },
            "Кейс 2: Мотивация и обратная связь": {
                "Как дать конструктивную обратную связь при срыве срока?": (
                    "Обратная связь работает лучше, когда опирается на факты и помогает исправить ситуацию:\n"
                    "1. Опиши конкретный факт и влияние срыва срока на дальнейший ход работы без ярлыков.\n"
                    "2. Спроси о причинах задержки и узких местах со стороны сотрудника.\n"
                    "3. Договоритесь о следующем шаге и новом реалистичном контрольном сроке."
                ),
                "Какие факторы чаще всего снижают вовлечённость сотрудников?": (
                    "Вовлечённость падает, когда люди не видят смысла работы, сталкиваются с хаосом или чувствуют несправедливость:\n"
                    "1. Подумай, чего в ситуации не хватает: ясности целей, ресурсов или признания вклада.\n"
                    "2. Отдели разовую усталость от системного недовольства процессами.\n"
                    "3. С какого вопроса ты бы начал разговор с участником команды?"
                ),
                "С чего начать разговор, если участник команды выгорает?": (
                    "При признаках выгорания важно сначала снизить давление и услышать человека:\n"
                    "1. Начни с безопасного, безоценочного вопроса о состоянии и текущей нагрузке.\n"
                    "2. Проверь, какие задачи сейчас отнимают больше всего сил без отдачи.\n"
                    "3. Какие временные меры разгрузки возможны уже на этой неделе?"
                ),
                "Дай 2 вопроса для самопроверки по управлению командой": (
                    "Проверь понимание темы двумя вопросами:\n"
                    "1. Чем безоценочная обратная связь по фактам отличается от критики личности?\n"
                    "2. Почему при снижении мотивации важно сначала разобраться в причинах, а не сразу усиливать контроль?"
                ),
            },
        },
    },
    "📈 Маркетинг": {
        "md_file": "orda_business.md",
        "cases": {
            "Кейс 1: Выбор канала привлечения": {
                "По каким критериям сравнить платный трафик и органику для стартапа?": (
                    "Платный трафик и органика решают задачи с разной скоростью и стоимостью:\n"
                    "1. Сравни их по скорости получения первых данных, стоимости привлечения и устойчивости эффекта.\n"
                    "2. Учти бюджет и время команды: органика требует регулярного контента/SEO, платный канал — тестов и бюджета.\n"
                    "3. Какой критерий сейчас критичнее для стартапа на раннем этапе?"
                ),
                "Что нужно проверить до запуска рекламы на новую аудиторию?": (
                    "До расхода бюджета важно убедиться, что продукт и посадочная страница готовы принять трафик:\n"
                    "1. Понятно ли целевому сегменту предложение и выгода с первых секунд?\n"
                    "2. Настроена ли аналитика и понятно ли, какое действие считается целевым?\n"
                    "3. Какую главную гипотезу об аудитории ты проверяешь этим запуском?"
                ),
                "Как понять, что проблема в оффере, а не в канале трафика?": (
                    "Раздели проблему привлечения кликов и проблему убедительности предложения:\n"
                    "1. Посмотри, доходит ли аудитория до ключевого действия и как реагирует на само предложение.\n"
                    "2. Если трафик целевой, но люди не оставляют заявку при понятной цене и условиях — часто слабый оффер.\n"
                    "3. Какие два варианта формулировки оффера ты бы сравнил на тесте?"
                ),
                "Дай 2 вопроса для самопроверки по каналам привлечения": (
                    "Проверь себя двумя вопросами:\n"
                    "1. В чём главное преимущество платного теста перед долгим развитием органического канала на старте?\n"
                    "2. Зачем проверять посадочную страницу и аналитику до масштабирования рекламы?"
                ),
            },
            "Кейс 2: Низкая конверсия на этапе воронки": {
                "С какого этапа воронки логичнее искать утечку лидов?": (
                    "Искать проблему удобнее там, где наибольший объём пользователей и резкий провал конверсии:\n"
                    "1. Разбей путь клиента на шаги и найди переход с самой заметной просадкой.\n"
                    "2. Проверь качество трафика на входе, чтобы не лечить «дыру» нецелевыми посетителями.\n"
                    "3. Какой шаг в твоём примере выглядит самым слабым звеном?"
                ),
                "Какие гипотезы сформулировать, если клики есть, а заявок мало?": (
                    "Если клики идут, но заявок мало, часто есть разрыв между ожиданием от объявления и тем, что происходит дальше:\n"
                    "1. Гипотеза про несоответствие ожидания и страницы/формы.\n"
                    "2. Гипотеза про трение на шаге заявки (сложная форма, непонятная цена, нехватка доверия).\n"
                    "3. Какую гипотезу проще и быстрее проверить первой?"
                ),
                "Как отличить проблему сегментации от слабого ценностного предложения?": (
                    "Сравни, попадает ли предложение в боль конкретной группы или не цепляет никого из-за размытости:\n"
                    "1. Посмотри, есть ли сегменты, где конверсия заметно выше средней.\n"
                    "2. Если один сегмент покупает хорошо, а другой нет — часто дело в сегментации; если почти никто — проверь ценностное предложение.\n"
                    "3. Как ты уточнишь портрет аудитории в своём кейсе?"
                ),
                "Дай 2 вопроса для самопроверки по воронке продаж": (
                    "Ответь на два вопроса:\n"
                    "1. Почему нельзя оценивать конверсию этапа воронки в отрыве от качества входящего трафика?\n"
                    "2. Что важно проверить, прежде чем менять дизайн кнопки или форму заявки?"
                ),
            },
        },
    },
    "🤖 ИИ в бизнесе": {
        "md_file": "orda_business.md",
        "cases": {
            "Кейс 1: Внедрение ИИ-ассистента в поддержку": {
                "Какие задачи стоит автоматизировать в первую очередь, а какие оставить человеку?": (
                    "В поддержке лучше начинать с типовых повторяющихся вопросов и оставлять человеку сложные и чувствительные случаи:\n"
                    "1. Выдели частые запросы с чёткими правилами и готовыми источниками знаний.\n"
                    "2. Оставь человеку ситуации с высоким риском ошибки, конфликтами, нестандартными исключениями и эмоциональным напряжением.\n"
                    "3. Какой типовой вопрос в твоём кейсе безопаснее всего отдать ассистенту первым?"
                ),
                "Какие риски галлюцинаций и ошибок важны для учебного ассистента?": (
                    "В обучении неверный или выдуманный ответ может закрепить у студента ложное правило или дать готовое решение вместо понимания:\n"
                    "1. Оцени, насколько критична ошибка в формуле, термине или оценке.\n"
                    "2. Проверь, опирается ли ассистент на проверенные материалы курса и признаёт ли, когда данных не хватает.\n"
                    "3. Какая проверка нужна до того, как ассистент увидит реальный студент?"
                ),
                "По каким метрикам оценить пользу ИИ до масштабного запуска?": (
                    "Оценивать ИИ стоит не только по скорости ответа, но и по качеству и разгрузке команды:\n"
                    "1. Посмотри на долю запросов, решённых без эскалации, и точность ответов по тестовому набору.\n"
                    "2. Отслеживай время реакции и нагрузку на кураторов/специалистов поддержки.\n"
                    "3. Какая метрика покажет, что ИИ действительно помогает, а не создаёт лишнюю работу?"
                ),
                "Дай 2 вопроса для самопроверки по сценариям ИИ": (
                    "Проверь себя двумя вопросами:\n"
                    "1. Почему для учебного ассистента опасно «угадывать» ответ, когда в материалах курса нет нужного фрагмента?\n"
                    "2. Зачем измерять качество ответов на тестовых примерах до запуска на всех пользователей?"
                ),
            },
            "Кейс 2: Правила честности и эскалация": {
                "Как настроить ИИ, чтобы он помогал думать, а не решал за студента?": (
                    "Чтобы ассистент развивал мышление, нужно задать правила работы в инструкции и проверять их на сложных запросах:\n"
                    "1. Запрети выдавать готовое решение контрольной или кейса вместо разбора шагов.\n"
                    "2. Задай формат: объяснение логики, мини-пример по аналогии и наводящие вопросы.\n"
                    "3. Как проверишь, что модель не сдаётся при просьбе «просто напиши ответ»?"
                ),
                "В каких ситуациях запрос должен сразу уходить к куратору или специалисту?": (
                    "Эскалация нужна там, где автоматический разбор недостаточен или опасен:\n"
                    "1. При попытках списывания/обхода проверки и спорных ситуациях по оцениванию.\n"
                    "2. Когда студент растерян, застрял на базовой теме или на грани отчисления.\n"
                    "3. Какой сигнал поможет быстрее подключить человека к разбору?"
                ),
                "Какие ограничения важно прописать в системной инструкции модели?": (
                    "Системная инструкция задаёт границы поведения, источники опоры и правила безопасности:\n"
                    "1. Опируйся только на переданные материалы и прямо говори, если информации не хватает.\n"
                    "2. Соблюдай академическую честность и не придумывай факты, цифры или правила.\n"
                    "3. Возвращай ответ в понятном и структурированном виде."
                ),
                "Дай 2 вопроса для самопроверки по управлению рисками ИИ": (
                    "Ответь на два вопроса:\n"
                    "1. Какие запросы студентов должны передаваться человеку с повышенным приоритетом?\n"
                    "2. Почему одного запрета «не выдумывай» в промпте бывает недостаточно без опоры на материалы и тестов?"
                ),
            },
        },
    },
}

TOP_FEATURES = pd.DataFrame({
    "Признак": [
        "Входы в LMS за 4 нед. (Logins_4_Weeks)",
        "Средняя недельная активность (Average_Weekly_Activity)",
        "Средний балл (Average_Grade)",
        "Доля сданных ДЗ (Completion_Rate)",
        "Обращения в поддержку (Inquiries_4_Weeks)",
    ],
    "Важность": [0.18, 0.17, 0.13, 0.10, 0.04],
})

st.set_page_config(page_title=f"{UNI} · Платформа и модель риска", page_icon="🍋", layout="centered")
st.markdown("""<style>
@import url('https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:wght@500;800&family=DM+Mono&display=swap');
:root{--bg:#FFF8D6;--uv:#3D2A8C;--cit:#DDE82B;--pk:#FFB6E1;--lv:#CFC4FF}
.stApp{background-color:var(--bg);background-image:linear-gradient(#e9e2a8 1px,transparent 1px),linear-gradient(90deg,#e9e2a8 1px,transparent 1px);background-size:28px 28px;font-family:'Bricolage Grotesque',sans-serif;color:var(--uv)}
header[data-testid=stHeader]{background:transparent}
h1,h2,h3,p,span,label,div{color:var(--uv)}
.hero{border:3px solid var(--uv);border-radius:24px;background:#fff;padding:22px 26px;box-shadow:6px 6px 0 var(--uv);position:relative;margin-bottom:20px}
.hero h1{font-size:2.2rem;font-weight:800;line-height:1.08;margin:6px 0}
.hero h1 mark{background:var(--cit);padding:0 8px;border-radius:8px;display:inline-block}
.tag{display:inline-block;font-family:'DM Mono',monospace;font-size:.72rem;border:2px solid var(--uv);border-radius:99px;padding:3px 12px;background:var(--pk);margin-right:6px;margin-bottom:4px}
.tag.b{background:var(--cit)}
.stk{position:absolute;right:18px;top:-16px;background:var(--uv);color:var(--bg)!important;font-family:'DM Mono',monospace;font-size:.75rem;padding:6px 12px;border-radius:10px;transform:rotate(4deg)}
.stk *{color:var(--bg)!important}
.card{border:2.5px solid var(--uv);border-radius:20px;background:#fff;padding:16px 18px;box-shadow:4px 4px 0 var(--uv);margin-bottom:12px}
.stButton>button{border:2.5px solid var(--uv);border-radius:99px;background:#fff;color:var(--uv);font-weight:800;box-shadow:3px 3px 0 var(--uv);transition:.12s;width:100%}
.stButton>button:hover{background:var(--cit);transform:translate(-1px,-1px);box-shadow:5px 5px 0 var(--uv);color:var(--uv);border-color:var(--uv)}
.stButton>button:active{transform:translate(2px,2px);box-shadow:1px 1px 0 var(--uv)}
.sel .stButton>button{background:var(--uv);color:var(--bg)}
[data-testid=stChatMessage]{background:#fff;border:2.5px solid var(--uv);border-radius:20px;box-shadow:4px 4px 0 var(--lv)}
.sec{font-family:'DM Mono',monospace;font-size:.8rem;margin:14px 0 6px}
</style>""", unsafe_allow_html=True)

def read_md_file(filename, folder="materials"):
    if not filename:
        return None
    path = os.path.join(folder, filename)
    if not os.path.isfile(path):
        return None
    with open(path, encoding="utf-8", errors="ignore") as f:
        txt = f.read().strip()
    return txt if txt else None

def find_snippet(md_text, query):
    if not md_text:
        return None
    parts = [p.strip() for p in re.split(r"\n\s*\n", md_text) if len(p.strip()) > 15]
    if not parts:
        return md_text[:200]
    words = set(re.findall(r"\w{3,}", query.lower()))
    best = max(parts, key=lambda p: sum(w in p.lower() for w in words))
    return best[:200]

def get_reply(subj, case_name, q):
    base_guide = CATALOG[subj]["cases"][case_name][q]
    target_md = CATALOG[subj]["md_file"]
    md_content = read_md_file(target_md)
    if md_content:
        snip = find_snippet(md_content, f"{case_name} {q}")
        suffix = " (общий материал платформы)" if target_md == "orda_business.md" else ""
        source_line = f"\n\n> 📎 Файл {target_md}{suffix}: {snip}…"
    else:
        source_line = ""
    return f"{case_name}\n\n{base_guide}{source_line}"

@st.cache_resource
def load_model_artifact():
    if os.path.isfile(MODEL_PATH):
        try:
            return joblib.load(MODEL_PATH)
        except Exception:
            return None
    return None

@st.cache_data
def load_scored_students():
    if os.path.isfile(SCORED_PATH):
        try:
            return pd.read_csv(SCORED_PATH)
        except Exception:
            return None
    return None

def heuristic_risk(logins, avg_grade, completion_rate, inquiries, has_debt, debt_over_30):
    score = 0.14
    if logins <= 15:
        score += 0.30
    elif logins <= 25:
        score += 0.10
    elif logins > 35:
        score -= 0.08
    if completion_rate < 0.70:
        score += 0.25
    elif completion_rate > 0.85:
        score -= 0.05
    if avg_grade < 60:
        score += 0.22
    elif avg_grade < 70:
        score += 0.10
    if debt_over_30:
        score += 0.12
    elif has_debt:
        score += 0.10
    if inquiries >= 4:
        score += 0.05
    return max(0.02, min(0.97, round(score, 3)))

def predict_student_risk(model, row_df, fallback_prob):
    if model is not None:
        try:
            if hasattr(model, "predict_proba"):
                return float(model.predict_proba(row_df)[0][1])
            pred = model.predict(row_df)[0]
            return float(pred)
        except Exception:
            pass
    return fallback_prob

def evaluate_triggers(logins, avg_grade, completion_rate, has_debt, debt_over_30):
    triggers = []
    if logins <= 15:
        triggers.append("🔴 Посещаемость ≤ 15 входов за 4 нед. (отток в группе ~46,5%) — срочный звонок куратора.")
    elif logins <= 25:
        triggers.append("🟡 Посещаемость 16–25 входов за 4 нед. (отток ~15,6%) — триггер внимания и разбор причин.")
    if completion_rate < 0.70:
        triggers.append("🔴 Выполнение ДЗ < 70% (отток в группе 45–57%) — разбор задолженностей и мини-план сдач.")
    if avg_grade < 60:
        triggers.append("🔴 Средний балл < 60 (отток 43–56%) — нужен персональный учебный план.")
    elif avg_grade < 70:
        triggers.append("🟡 Средний балл < 70 (отток ~24%) — подключить тьютора для разбора сложных тем.")
    if debt_over_30:
        triggers.append("🔴 Просрочка оплаты > 30 дней — предложить реструктуризацию или рассрочку.")
    elif has_debt:
        triggers.append("🟡 Есть долг без просрочки > 30 дней (ранний сигнал, отток ~28,5% при долге до 100 тыс. ₸) — мягкое напоминание и план оплаты.")
    return triggers
    st.markdown(f"""<div class="hero"><div class="stk">✦ Orda Business</div>
<span class="tag b">Учебная платформа</span><span class="tag">Кейсы + ML-риск оттока</span>
<h1>{UNI}:<br><mark>обучение</mark> и прогноз риска</h1>
<div style="font-size:.95rem">Разбор примеров по шагам и интерактивная оценка риска отчисления студентов.</div></div>""", unsafe_allow_html=True)

tab_student, tab_risk = st.tabs(["🍋 Тренажёр ученика", "📊 Риск оттока и кураторы"])

with tab_student:
    ss = st.session_state
    ss.setdefault("subj", list(CATALOG)[0])
    cases_for_subj = list(CATALOG[ss.subj]["cases"].keys())
    ss.setdefault("case", cases_for_subj[0])
    if ss.case not in cases_for_subj:
        ss.case = cases_for_subj[0]
    ss.setdefault("msgs", [])

    st.markdown('<div class="sec">/ 01 выбери предмет</div>', unsafe_allow_html=True)
    cols = st.columns(len(CATALOG))
    for col, s in zip(cols, CATALOG):
        with col:
            st.markdown(f'<div class="{"sel" if ss.subj == s else ""}">', unsafe_allow_html=True)
            if st.button(s, key=f"subj_{s}"):
                ss.subj = s
                ss.case = list(CATALOG[s]["cases"].keys())[0]
                st.rerun()
            st.markdown("</div>", unsafe_allow_html=True)

    st.markdown('<div class="sec">/ 02 выбери пример</div>', unsafe_allow_html=True)
    case_names = list(CATALOG[ss.subj]["cases"].keys())
    c_cols = st.columns(len(case_names))
    for col, cname in zip(c_cols, case_names):
        with col:
            st.markdown(f'<div class="{"sel" if ss.case == cname else ""}">', unsafe_allow_html=True)
            if st.button(cname, key=f"case_{ss.subj}_{cname}"):
                ss.case = cname
                st.rerun()
            st.markdown("</div>", unsafe_allow_html=True)

    st.markdown('<div class="sec">/ 03 выбери готовый вопрос</div>', unsafe_allow_html=True)
    questions = list(CATALOG[ss.subj]["cases"][ss.case].keys())
    picked_q = None
    q_cols = st.columns(2)
    for idx, q_text in enumerate(questions):
        if q_cols[idx % 2].button(q_text, key=f"q_{ss.subj}_{ss.case}_{idx}"):
            picked_q = q_text

    if picked_q:
        reply = get_reply(ss.subj, ss.case, picked_q)
        ss.msgs.append({"role": "user", "text": f"{ss.case} — {picked_q}"})
        ss.msgs.append({"role": "assistant", "text": reply})
        st.rerun()

    if ss.msgs:
        st.markdown('<div class="sec">/ 04 ответ бота</div>', unsafe_allow_html=True)
        for m in ss.msgs[-6:]:
            with st.chat_message(m["role"], avatar="🧑‍🎓" if m["role"] == "user" else "🍋"):
                st.markdown(m["text"])

with tab_risk:
    model = load_model_artifact()
    scored_df = load_scored_students()

    st.markdown('<div class="sec">/ 01 сводка по скорингу (2 000 студентов)</div>', unsafe_allow_html=True)
    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Высокий риск", "282", "≥ 0.65")
    k2.metric("Средний риск", "233", "0.35–0.65")
    k3.metric("Низкий риск", "1 485", "< 0.35")
    k4.metric("Средний отток", "14,6%", "по базе")

    st.markdown('<div class="sec">/ 02 симулятор риска студента</div>', unsafe_allow_html=True)
    c_left, c_right = st.columns([1.15, 1])

    with c_left:
        with st.container(border=True):
            logins = st.slider("Входы в LMS за 4 недели", 0, 70, 14)
            avg_weekly = st.slider("Средняя недельная активность", 0.0, 15.0, round(logins / 4.0, 1), step=0.5)
            completion_pct = st.slider("Выполнено заданий (%)", 0, 100, 62)
            avg_grade = st.slider("Средний балл", 30.0, 100.0, 64.0, step=0.5)
            inquiries = st.slider("Обращений в поддержку за 4 недели", 0, 10, 3)
            has_debt = st.checkbox("Есть задолженность по оплате", value=True)
            debt_over_30 = st.checkbox("Просрочка > 30 дней", value=False)
            debt_amount = st.number_input("Сумма долга (KZT)", min_value=0, max_value=300000, value=65000 if has_debt else 0, step=5000)
            completion_rate = completion_pct / 100.0
    expected_hw = 8.0
    submitted_hw = round(expected_hw * completion_rate, 1)

    input_row = pd.DataFrame([{
        "Logins_4_Weeks": logins,
        "Average_Weekly_Activity": avg_weekly,
        "Assignments_Submitted": submitted_hw,
        "Assignments_Expected": expected_hw,
        "Completion_Rate": completion_rate,
        "Inquiries_4_Weeks": inquiries,
        "Average_Grade": avg_grade,
        "Debt_Amount_KZT": debt_amount,
        "Debt_Over_30_Days": "Yes" if debt_over_30 else "No",
        "Has_Debt": 1 if has_debt else 0,
    }])

    fb_prob = heuristic_risk(logins, avg_grade, completion_rate, inquiries, has_debt, debt_over_30)
    prob = predict_student_risk(model, input_row, fb_prob)

    if prob >= 0.65:
        risk_label = "🔴 Высокий риск"
    elif prob >= 0.35:
        risk_label = "🟡 Средний риск"
    else:
        risk_label = "🟢 Низкий риск"

    triggers = evaluate_triggers(logins, avg_grade, completion_rate, has_debt, debt_over_30)

    with c_right:
        with st.container(border=True):
            st.markdown(f"### {risk_label}")
            st.metric("Вероятность отчисления", f"{prob * 100:.1f}%")
            st.progress(min(max(prob, 0.0), 1.0))
            st.caption(f"Сработало триггеров куратора: {len(triggers)}")
            if triggers:
                for t in triggers:
                    st.markdown(f"- {t}")
            else:
                st.success("Пороги риска не превышены — студент в стабильной зоне.")

    st.markdown('<div class="sec">/ 03 топ-5 факторов влияния на модель</div>', unsafe_allow_html=True)
    st.bar_chart(TOP_FEATURES.set_index("Признак")["Важность"], horizontal=True)

    if scored_df is not None and not scored_df.empty:
        st.markdown('<div class="sec">/ 04 список студентов из скоринга</div>', unsafe_allow_html=True)
        risk_col = next((c for c in ["Risk_Level", "risk_level", "Segment"] if c in scored_df.columns), None)
        prob_col = next((c for c in ["Churn_Probability", "churn_probability", "Probability"] if c in scored_df.columns), None)

        view_df = scored_df.copy()
        if risk_col:
            options = ["Все"] + sorted(view_df[risk_col].dropna().astype(str).unique().tolist())
            selected_risk = st.selectbox("Фильтр по уровню риска", options)
            if selected_risk != "Все":
                view_df = view_df[view_df[risk_col].astype(str) == selected_risk]
        if prob_col:
            view_df = view_df.sort_values(by=prob_col, ascending=False)

        st.dataframe(view_df.head(30), use_container_width=True, hide_index=True)
    else:
        st.info("Файл model_artifacts/scored_students.csv пока не найден в папке проекта — симулятор выше работает в автономном режиме.")

st.caption("Orda Business · учебный тренажёр и оценка риска оттока.")
