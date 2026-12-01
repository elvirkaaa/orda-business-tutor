import os, re, html
try:
    import joblib
except ImportError:
    joblib = None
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

st.set_page_config(page_title=f"{UNI} · Платформа", page_icon="🍋", layout="centered")
st.markdown("""<style>
@import url('https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:wght@500;800&family=DM+Mono:wght@400;500&display=swap');
:root{--bg:#FFF8D6;--uv:#3D2A8C;--cit:#DDE82B;--pk:#FFB6E1;--lv:#CFC4FF;--hi:#FF7A6B;--mid:#FFD84D;--lo:#9BE7C4}
.stApp{background-color:var(--bg);background-image:linear-gradient(#e9e2a8 1px,transparent 1px),linear-gradient(90deg,#e9e2a8 1px,transparent 1px);background-size:28px 28px;font-family:'Bricolage Grotesque',sans-serif;color:var(--uv)}
header[data-testid=stHeader]{background:transparent}
h1,h2,h3,p,span,label,div,li{color:var(--uv)}
.hero{border:3px solid var(--uv);border-radius:24px;background:#fff;padding:22px 26px;box-shadow:6px 6px 0 var(--uv);position:relative;margin:18px 0 22px}
.hero h1{font-size:2.3rem;font-weight:800;line-height:1.08;margin:8px 0;padding:0}
.hero h1 mark{background:var(--cit);color:var(--uv);padding:0 8px;border-radius:8px;display:inline-block;transform:rotate(-1.5deg)}
.hero .sub{font-size:.95rem}
.tag{display:inline-block;font-family:'DM Mono',monospace;font-size:.72rem;border:2px solid var(--uv);border-radius:99px;padding:3px 12px;background:var(--pk);margin-right:6px;margin-bottom:4px}
.tag.b{background:var(--cit)}
.stk{position:absolute;right:18px;top:-16px;background:var(--uv);font-family:'DM Mono',monospace;font-size:.75rem;padding:6px 12px;border-radius:10px;transform:rotate(4deg)}
.stk,.stk *{color:var(--bg)!important}
.sec{font-family:'DM Mono',monospace;font-size:.8rem;margin:20px 0 8px}
/* tabs as pills */
.stTabs [data-baseweb=tab-list]{gap:10px;border:none;padding:6px 4px 10px}
.stTabs [data-baseweb=tab-highlight],.stTabs [data-baseweb=tab-border]{display:none}
.stTabs button[data-baseweb=tab]{border:2.5px solid var(--uv);border-radius:99px;background:#fff;padding:6px 18px;box-shadow:3px 3px 0 var(--uv);height:auto}
.stTabs button[data-baseweb=tab] p{font-weight:800;font-size:.95rem}
.stTabs button[aria-selected=true]{background:var(--uv)}
.stTabs button[aria-selected=true] p{color:var(--bg)!important}
/* buttons */
.stButton>button{border:2.5px solid var(--uv);border-radius:99px;background:#fff;color:var(--uv);font-weight:800;box-shadow:3px 3px 0 var(--uv);transition:.12s;width:100%}
.stButton>button:hover{background:var(--cit);transform:translate(-1px,-1px);box-shadow:5px 5px 0 var(--uv);color:var(--uv);border-color:var(--uv)}
.stButton>button:active{transform:translate(2px,2px);box-shadow:1px 1px 0 var(--uv)}
.sel .stButton>button{background:var(--uv);color:var(--bg)}
.sel .stButton>button p{color:var(--bg)}
[data-testid=stChatMessage]{background:#fff;border:2.5px solid var(--uv);border-radius:20px;box-shadow:4px 4px 0 var(--lv)}
/* inputs */
[data-baseweb=select]>div,[data-baseweb=input]{border:2.5px solid var(--uv)!important;border-radius:14px!important;background:#fff!important}
[data-baseweb=select] *,[data-baseweb=input] input{color:var(--uv)!important}
[data-testid=stExpander]{border:2.5px solid var(--uv);border-radius:16px;background:#fff;box-shadow:3px 3px 0 var(--lv)}
[data-testid=stDataFrame]{border:2.5px solid var(--uv);border-radius:16px;overflow:hidden;box-shadow:4px 4px 0 var(--uv)}
.st-key-sim_in{border:3px solid var(--uv);border-radius:22px;background:#fff;padding:14px 18px;box-shadow:5px 5px 0 var(--uv)}
/* curator blocks */
.tiles{display:grid;grid-template-columns:repeat(4,1fr);gap:14px;margin:6px 0 10px}
@media(max-width:700px){.tiles,.steps{grid-template-columns:repeat(2,1fr)!important}}
.tile{border:3px solid var(--uv);border-radius:20px;padding:12px 14px;box-shadow:4px 4px 0 var(--uv);background:#fff}
.tile:nth-child(odd){transform:rotate(-1deg)}.tile:nth-child(even){transform:rotate(1deg)}
.tile.hi{background:var(--hi)}.tile.mid{background:var(--mid)}.tile.lo{background:var(--lo)}.tile.all{background:var(--lv)}
.tile .n{font-size:2.3rem;font-weight:800;line-height:1}
.tile .l{font-weight:800;font-size:.95rem;margin-top:4px}
.tile .s{font-size:.76rem}
.steps{display:grid;grid-template-columns:repeat(3,1fr);gap:12px;margin-bottom:6px}
.step{border:2.5px solid var(--uv);border-radius:18px;background:#fff;padding:12px 14px 12px 54px;position:relative;box-shadow:3px 3px 0 var(--lv);font-size:.88rem}
.step .num{position:absolute;left:12px;top:12px;width:30px;height:30px;border-radius:50%;background:var(--cit);border:2.5px solid var(--uv);display:flex;align-items:center;justify-content:center;font-family:'DM Mono',monospace;font-weight:800}
.scard{border:2.5px solid var(--uv);border-left:14px solid var(--uv);border-radius:18px;background:#fff;padding:12px 16px;box-shadow:4px 4px 0 var(--uv);margin:14px 0 6px}
.scard.hi{border-left-color:var(--hi)}.scard.mid{border-left-color:var(--mid)}.scard.lo{border-left-color:var(--lo)}
.scard .top{display:flex;gap:10px;align-items:center;flex-wrap:wrap}
.sid{font-family:'DM Mono',monospace;font-weight:500;font-size:1.05rem}
.chip{display:inline-block;border:2px solid var(--uv);border-radius:99px;padding:1px 10px;font-size:.76rem;font-weight:800;background:#fff}
.chip.hi{background:var(--hi)}.chip.mid{background:var(--mid)}.chip.lo{background:var(--lo)}
.pct{margin-left:auto;font-weight:800;font-size:1.6rem}
.bar{height:12px;border:2px solid var(--uv);border-radius:99px;background:#fff;overflow:hidden;margin:8px 0}
.bar i{display:block;height:100%;background:var(--uv)}
.why{font-size:.88rem;line-height:1.5}
.why .dot{display:inline-block;width:10px;height:10px;border-radius:50%;border:2px solid var(--uv);margin-right:6px}
.dot.hi{background:var(--hi)}.dot.mid{background:var(--mid)}.dot.lo{background:var(--lo)}
.why .do{font-family:'DM Mono',monospace;font-size:.74rem;background:var(--lv);border-radius:8px;padding:1px 7px;margin-left:4px}
.meta{font-family:'DM Mono',monospace;font-size:.72rem}
.res{border:3px solid var(--uv);border-radius:22px;padding:16px 18px;box-shadow:5px 5px 0 var(--uv);background:#fff}
.res.hi{background:var(--hi)}.res.mid{background:var(--mid)}.res.lo{background:var(--lo)}
.res .big{font-size:3rem;font-weight:800;line-height:1}
.res .lab{font-weight:800;font-size:1.3rem}
.res .bar{background:#fff;height:16px}
.res .why{background:#fff;border:2px solid var(--uv);border-radius:14px;padding:8px 12px;margin-top:10px}
.fact{display:flex;align-items:center;gap:10px;margin:8px 0;font-size:.9rem}
.fact .nm{width:44%}
.fact .tr{flex:1;height:16px;border:2px solid var(--uv);border-radius:99px;background:#fff;overflow:hidden}
.fact .tr i{display:block;height:100%;background:var(--cit);border-right:2px solid var(--uv)}
.note{border:2.5px dashed var(--uv);border-radius:16px;background:var(--lv);padding:10px 14px;font-size:.88rem;margin:12px 0}
.card{border:2.5px solid var(--uv);border-radius:18px;background:#fff;padding:12px 16px;box-shadow:4px 4px 0 var(--uv);margin:10px 0;font-size:.9rem}
.card.hi{background:var(--hi)}.card.mid{background:var(--mid)}.card.lo{background:var(--lo)}
</style>""", unsafe_allow_html=True)

def h(s): st.markdown(s, unsafe_allow_html=True)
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
    if joblib is not None and os.path.isfile(MODEL_PATH):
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


# ───────── куратор: логика ─────────
LVL = {"hi": ("🔴", "Высокий риск"), "mid": ("🟡", "Средний риск"), "lo": ("🟢", "Низкий риск")}
RU2LVL = {"hi": "Высокий", "mid": "Средний", "lo": "Низкий"}
FACTORS = [("Как часто заходит в LMS", 0.18), ("Сколько занимается в неделю", 0.17), ("Средний балл", 0.13),
           ("Доля сданных заданий", 0.10), ("Обращения в поддержку", 0.04)]
DRAFT = {
    "logins": "Мы заметили, что вас давно не было в LMS — всё ли в порядке? Можем подстроить график под вас.",
    "hw": "Накопились несданные задания — давайте вместе составим короткий план сдачи, шаг за шагом.",
    "grade": "По некоторым темам нужна поддержка — можем подключить тьютора, чтобы спокойно всё разобрать.",
    "debt30": "Хотим обсудить удобный вариант оплаты: есть рассрочка и реструктуризация.",
    "debt": "Мягко напоминаем про оплату — если нужно, подберём удобный график платежей.",
    "inq": "Вы часто обращались в поддержку — проверим, что все вопросы решены.",
    "ok": "Хотим узнать, как идёт обучение и нужна ли вам помощь.",
}

def level_of(p): return "hi" if p >= 0.65 else "mid" if p >= 0.35 else "lo"

def reasons(logins, grade, comp, has_debt, debt30, inq):
    r = []
    if logins <= 15: r.append(("hi", "logins", "Редко заходит в LMS: ≤ 15 входов за 4 недели", "позвонить в ближайшие дни"))
    elif logins <= 25: r.append(("mid", "logins", "Заходит нечасто: 16–25 входов за 4 недели", "написать и узнать, что мешает"))
    if comp < 0.70: r.append(("hi", "hw", "Сдано меньше 70% заданий", "составить мини-план сдачи"))
    if grade < 60: r.append(("hi", "grade", "Средний балл ниже 60", "составить персональный план"))
    elif grade < 70: r.append(("mid", "grade", "Средний балл ниже 70", "подключить тьютора"))
    if debt30: r.append(("hi", "debt30", "Оплата просрочена больше 30 дней", "предложить рассрочку"))
    elif has_debt: r.append(("mid", "debt", "Есть долг по оплате", "мягко напомнить, предложить план"))
    if inq >= 4: r.append(("mid", "inq", "Много обращений в поддержку", "проверить, решены ли вопросы"))
    return r

def draft(rs):
    keys = [k for _, k, _, _ in sorted(rs, key=lambda x: x[0] != "hi")][:2]
    body = " ".join(DRAFT[k] for k in keys) or DRAFT["ok"]
    return f"Здравствуйте, [имя]! Это куратор {UNI}. {body} Когда вам удобно коротко созвониться или переписать? 🍋"

def why_html(rs):
    if not rs: return '<div class="why"><span class="dot lo"></span>Явных тревожных сигналов нет</div>'
    return '<div class="why">' + "".join(
        f'<div><span class="dot {lv}"></span>{html.escape(t)} <span class="do">→ {html.escape(a)}</span></div>' for lv, _, t, a in rs) + "</div>"

def num(row, names, default):
    for n in names:
        if n in row.index and pd.notna(row[n]):
            try: return float(row[n])
            except Exception: pass
    return default

def flag(row, names):
    for n in names:
        if n in row.index and pd.notna(row[n]):
            return str(row[n]).strip().lower() in ("1", "1.0", "yes", "true", "да", "y")
    return False

def first_col(df, names): return next((c for c in names if c in df.columns), None)

DEMO = pd.DataFrame({
    "Student_ID": ["STU_DEMO1", "STU_DEMO2", "STU_DEMO3", "STU_DEMO4", "STU_DEMO5", "STU_DEMO6"],
    "Region": ["Almaty", "Astana", "Turkistan", "Almaty", "Atyrau", "Astana"], "Program_Year": [1, 2, 1, 3, 2, 1],
    "Logins_4_Weeks": [9, 14, 22, 30, 12, 48], "Average_Grade": [52, 64, 68, 74, 58, 88],
    "Completion_Rate": [0.45, 0.62, 0.72, 0.80, 0.55, 0.95], "Has_Debt": [1, 1, 1, 0, 1, 0],
    "Debt_Over_30_Days": ["Yes", "No", "No", "No", "Yes", "No"], "Inquiries_4_Weeks": [5, 3, 1, 0, 4, 0],
    "Churn_Probability": [0.93, 0.89, 0.46, 0.18, 0.81, 0.04]})

@st.cache_data
def prepare(df):
    d = df.copy()
    pc = first_col(d, ["Churn_Probability", "churn_probability", "Probability", "Risk_Score"])
    rs_all, probs = [], []
    for _, row in d.iterrows():
        lg = num(row, ["Logins_4_Weeks"], 30); gr = num(row, ["Average_Grade"], 75)
        cp = num(row, ["Completion_Rate"], 0.85); cp = cp / 100 if cp > 1 else cp
        hd = flag(row, ["Has_Debt"]) or num(row, ["Debt_Amount_KZT"], 0) > 0; d30 = flag(row, ["Debt_Over_30_Days"]); iq = num(row, ["Inquiries_4_Weeks"], 0)
        rs_all.append(reasons(lg, gr, cp, hd, d30, iq))
        p = num(row, [pc], None) if pc else None
        probs.append(p if p is not None else heuristic_risk(lg, gr, cp, iq, hd, d30))
    d["_p"] = [x / 100 if x > 1 else x for x in probs]
    d["_lvl"] = d["_p"].map(level_of)
    d["_why"] = rs_all
    return d

# ───────── страница 1: тренажёр ─────────
tab_student, tab_risk = st.tabs(["🍋 Тренажёр ученика", "📊 Панель куратора"])

with tab_student:
    h(f"""<div class="hero"><div class="stk">✦ {UNI}</div>
<span class="tag b">Бот для учеников</span><span class="tag">Кейсы + материалы курса</span>
<h1>{UNI}:<br>разбор <mark>примеров</mark> и вопросов</h1>
<div class="sub">Выбирай предмет, пример и готовый вопрос — бот подскажет логику шагами.</div></div>""")
    ss = st.session_state
    ss.setdefault("subj", list(CATALOG)[0])
    cases_for_subj = list(CATALOG[ss.subj]["cases"].keys())
    ss.setdefault("case", cases_for_subj[0])
    if ss.case not in cases_for_subj: ss.case = cases_for_subj[0]
    ss.setdefault("msgs", [])

    h('<div class="sec">/ 01 выбери предмет</div>')
    for col, s in zip(st.columns(len(CATALOG)), CATALOG):
        with col:
            h(f'<div class="{"sel" if ss.subj == s else ""}">')
            if st.button(s, key=f"subj_{s}"):
                ss.subj = s; ss.case = list(CATALOG[s]["cases"].keys())[0]; st.rerun()
            h("</div>")

    h('<div class="sec">/ 02 выбери пример</div>')
    case_names = list(CATALOG[ss.subj]["cases"].keys())
    for col, cname in zip(st.columns(len(case_names)), case_names):
        with col:
            h(f'<div class="{"sel" if ss.case == cname else ""}">')
            if st.button(cname, key=f"case_{ss.subj}_{cname}"):
                ss.case = cname; st.rerun()
            h("</div>")

    h('<div class="sec">/ 03 выбери готовый вопрос</div>')
    questions = list(CATALOG[ss.subj]["cases"][ss.case].keys())
    picked_q = None
    q_cols = st.columns(2)
    for idx, q_text in enumerate(questions):
        if q_cols[idx % 2].button(q_text, key=f"q_{ss.subj}_{ss.case}_{idx}"): picked_q = q_text
    if picked_q:
        ss.msgs.append({"role": "user", "text": f"{ss.case} — {picked_q}"})
        ss.msgs.append({"role": "assistant", "text": get_reply(ss.subj, ss.case, picked_q)})
        st.rerun()
    if ss.msgs:
        h('<div class="sec">/ 04 ответ бота</div>')
        for m in ss.msgs[-6:]:
            with st.chat_message(m["role"], avatar="🧑‍🎓" if m["role"] == "user" else "🍋"):
                st.markdown(m["text"])

# ───────── страница 2: панель куратора ─────────
with tab_risk:
    model = load_model_artifact()
    raw = load_scored_students()
    is_demo = raw is None or raw.empty
    df = prepare(DEMO if is_demo else raw)

    h(f"""<div class="hero"><div class="stk">✦ для кураторов</div>
<span class="tag b">Без кода и формул</span><span class="tag">Прогноз риска ухода</span>
<h1>Панель куратора:<br>кому <mark>написать</mark> сегодня</h1>
<div class="sub">Здесь видно, кто из студентов может уйти, почему, и что сказать. Модель только подсказывает — решение всегда за вами.</div></div>
<div class="steps">
<div class="step"><div class="num">1</div><b>Откройте «Кому написать».</b> Самые рискованные студенты уже наверху.</div>
<div class="step"><div class="num">2</div><b>Прочитайте причины</b> и скопируйте готовое сообщение.</div>
<div class="step"><div class="num">3</div><b>Сомневаетесь?</b> Проверьте студента вручную на вкладке «Проверить студента».</div></div>""")

    t_list, t_sim, t_help = st.tabs(["📋 Кому написать", "🧪 Проверить студента", "📖 Как читать"])

    # --- вкладка 1
    with t_list:
        if is_demo:
            h('<div class="note">🧸 Файл со студентами не найден — показаны <b>демо-данные</b> (6 студентов). Положите <code>model_artifacts/scored_students.csv</code> в проект, и здесь появятся реальные.</div>')
        n = len(df); cnt = df["_lvl"].value_counts()
        ch = first_col(df, ["Churned", "Churn", "Dropped_Out", "Dropout", "Is_Churned"])
        avg = (df[ch].astype(str).str.lower().isin(["yes", "1", "true", "да"]).mean() * 100) if ch and not is_demo else df["_p"].mean() * 100
        h('<div class="sec">/ 01 сводка</div>')
        h(f"""<div class="tiles">
<div class="tile hi"><div class="n">{cnt.get('hi', 0):,}</div><div class="l">🔴 Высокий риск</div><div class="s">звонок на этой неделе</div></div>
<div class="tile mid"><div class="n">{cnt.get('mid', 0):,}</div><div class="l">🟡 Средний риск</div><div class="s">написать и узнать причину</div></div>
<div class="tile lo"><div class="n">{cnt.get('lo', 0):,}</div><div class="l">🟢 Низкий риск</div><div class="s">всё в порядке</div></div>
<div class="tile all"><div class="n">{avg:.1f}%</div><div class="l">Средний отток</div><div class="s">всего студентов: {n:,}</div></div></div>""".replace(",", " "))

        h('<div class="sec">/ 02 кому написать</div>')
        f1, f2, f3 = st.columns(3)
        lvl_pick = f1.selectbox("Уровень риска", ["Высокий", "Средний", "Низкий", "Все"], key="f_lvl")
        rc = first_col(df, ["Region", "region"])
        reg_pick = f2.selectbox("Регион", ["Все"] + (sorted(df[rc].dropna().astype(str).unique()) if rc else []), key="f_reg")
        top_n = f3.selectbox("Сколько показать", [5, 10, 20], key="f_n")
        v = df
        if lvl_pick != "Все": v = v[v["_lvl"] == {"Высокий": "hi", "Средний": "mid", "Низкий": "lo"}[lvl_pick]]
        if rc and reg_pick != "Все": v = v[v[rc].astype(str) == reg_pick]
        v = v.sort_values("_p", ascending=False)
        idc = first_col(df, ["Student_ID", "student_id", "ID"])
        if v.empty: h('<div class="note">По этим фильтрам студентов нет 🎉</div>')
        h(f'<div class="meta">найдено: {len(v)} · показаны первые {min(top_n, len(v))}</div>')
        for i, (ix, r) in enumerate(v.head(top_n).iterrows()):
            sid = html.escape(str(r[idc])) if idc else f"№{ix}"
            ic, lt = LVL[r["_lvl"]]
            extra = " · ".join(f"{lab}: {html.escape(str(r[c]))}" for lab, c in [("Регион", rc), ("Курс", first_col(df, ["Program_Year"])), ("Направление", first_col(df, ["Course_Track"]))] if c)
            h(f"""<div class="scard {r['_lvl']}"><div class="top"><span class="sid">{sid}</span><span class="chip {r['_lvl']}">{ic} {lt}</span><span class="pct">{r['_p'] * 100:.0f}%</span></div>
<div class="bar"><i style="width:{r['_p'] * 100:.0f}%"></i></div>{why_html(r['_why'])}<div class="meta">{extra}</div></div>""")
            with st.expander("✉️ Черновик сообщения (скопируйте и отредактируйте)"):
                st.code(draft(r["_why"]), language=None)
        h('<div class="note">⚠️ Оценка модели — подсказка, а не приговор. Итоговое решение принимает куратор после разговора со студентом.</div>')

        with st.expander("🗂 Полная таблица студентов"):
            t = pd.DataFrame({"Студент": v[idc].astype(str) if idc else v.index.astype(str), "Уровень": v["_lvl"].map(RU2LVL),
                              "Вероятность ухода": (v["_p"] * 100).round(0)})
            for lab, c in [("Входы в LMS", "Logins_4_Weeks"), ("Средний балл", "Average_Grade"), ("Регион", "Region"), ("Курс", "Program_Year"), ("Направление", "Course_Track")]:
                if c in v.columns: t[lab] = v[c]
            st.dataframe(t, hide_index=True, width="stretch", column_config={
                "Вероятность ухода": st.column_config.ProgressColumn(min_value=0, max_value=100, format="%d%%")})

    # --- вкладка 2
    with t_sim:
        h('<div class="sec">/ двигайте ползунки — справа сразу видно риск</div>')
        c_l, c_r = st.columns([1.1, 1])
        with c_l:
            with st.container(key="sim_in"):
                logins = st.slider("Сколько раз заходил в LMS за 4 недели", 0, 70, 14)
                completion_pct = st.slider("Сколько заданий сдано (%)", 0, 100, 62)
                avg_grade = st.slider("Средний балл", 30.0, 100.0, 64.0, step=0.5)
                has_debt = st.checkbox("Есть долг по оплате", value=True)
                debt_over_30 = st.checkbox("Просрочка больше 30 дней", value=False, disabled=not has_debt)
                with st.expander("Ещё параметры"):
                    avg_weekly = st.slider("Часов активности в неделю", 0.0, 15.0, 3.5, step=0.5)
                    inquiries = st.slider("Обращений в поддержку за 4 недели", 0, 10, 3)
                    debt_amount = st.number_input("Сумма долга (₸)", 0, 300000, 65000, step=5000, disabled=not has_debt)
        if not has_debt: debt_amount, debt_over_30 = 0, False
        expected_hw = 8
        submitted_hw = round(expected_hw * completion_pct / 100)
        completion_rate = submitted_hw / expected_hw
        row = pd.DataFrame([{"Logins_4_Weeks": logins, "Average_Weekly_Activity": avg_weekly, "Assignments_Submitted": submitted_hw,
                             "Assignments_Expected": expected_hw, "Completion_Rate": completion_rate, "Inquiries_4_Weeks": inquiries,
                             "Average_Grade": avg_grade, "Debt_Amount_KZT": debt_amount,
                             "Debt_Over_30_Days": "Yes" if debt_over_30 else "No", "Has_Debt": 1 if has_debt else 0}])
        fb = heuristic_risk(logins, avg_grade, completion_rate, inquiries, has_debt, debt_over_30)
        prob = float(min(max(predict_student_risk(model, row, fb), 0.0), 1.0))
        lv = level_of(prob); ic, lt = LVL[lv]
        rs = reasons(logins, avg_grade, completion_rate, has_debt, debt_over_30, inquiries)
        with c_r:
            h(f"""<div class="res {lv}"><div class="lab">{ic} {lt}</div><div class="big">{prob * 100:.0f}%</div><div class="meta">вероятность, что студент уйдёт</div>
<div class="bar"><i style="width:{prob * 100:.0f}%"></i></div>{why_html(rs)}</div>""")
        h('<div class="sec">/ готовое сообщение для этого студента</div>')
        st.code(draft(rs), language=None)
        h('<div class="note">Это тренажёр: цифры не из базы, а из ползунков. Он помогает понять, какие признаки сильнее всего тянут риск вверх.</div>')

    # --- вкладка 3
    with t_help:
        h("""<div class="sec">/ что значат цвета</div>
<div class="card hi"><b>🔴 Высокий (от 65%)</b> — студент, скорее всего, уйдёт без помощи. Позвоните или напишите в ближайшие дни.</div>
<div class="card mid"><b>🟡 Средний (35–65%)</b> — есть тревожные признаки. Напишите, узнайте, что мешает учиться.</div>
<div class="card lo"><b>🟢 Низкий (до 35%)</b> — всё стабильно. Достаточно общего контакта.</div>
<div class="sec">/ на что смотрит модель</div>""")
        h("".join(f'<div class="fact"><div class="nm">{n}</div><div class="tr"><i style="width:{w / 0.18 * 100:.0f}%"></i></div><b>{w:.2f}</b></div>' for n, w in FACTORS))
        h("""<div class="meta">Чем длиннее полоска, тем сильнее признак влияет на прогноз.</div>
<div class="sec">/ важно помнить</div>
<div class="note">🤝 Модель не знает личных обстоятельств студента. Она подсказывает, с кем поговорить в первую очередь, но решение принимает человек.<br>🔒 В списке только ID студентов — без имён. Не пересылайте таблицу за пределы команды.<br>🔁 Данные обновляются при каждом новом скоринге — смотрите дату файла.</div>""")

st.caption(f"{UNI} · учебный прототип. Все данные вымышленные.")
