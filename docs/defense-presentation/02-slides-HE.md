# 02 — Слайды защиты (Иврит с транслитерацией + Русский)

> Формат каждой реплики:
> 1. Иврит (исходный текст для презентации)
> 2. *Курсив: кириллическая транслитерация (чтобы ведущий мог озвучить, не читая иврит)*
> 3. Русский перевод (смысл реплики)

---

## Слайд 1 — Титульный / Крючок (0:30)

**Order Service: מלחיצת «הזמן» ועד «שולם» בשלוש דקות פריסה**

*Ордер Сервис: ми-лехицат «hазмен» ве-ад «шулам» бе-шалош дакот приса*

Order Service: от нажатия «Заказать» до «Оплачено» за три минуты деплоя

---

שלום. קוראים לי [שם], והיום אני מגן על תשתית שירות ההזמנות של פלטפורמת משלוחי האוכל. ב-15 דקות אראה לכם: איך בנויה כל המערכת, אילו תקלות מצאנו בהרצה הראשונה מקצה לקצה של התשלום, למה כל ארבע התקלות לא היו בלוגיקה אלא בתפרים שבין הרכיבים, ואיך בנינו פריסה ל-production בלחיצת כפתור אחת בשלוש דקות. מתחילים.

*Шалом. Коръим ли [Шем], ве-hайом ани меген аль таштит шерут ha-hазманот шель платформат мишлохей ha-охель. Бе-15 дакот эръэ лахем: эйх бнуя коль ha-маарехет, эйлу ткалот мацану ба-hараца ha-ришона ми-каце ле-каце шель ha-ташлум, лама коль арба ha-ткалот ло hайу ба-логика эла ба-тфарим ше-бейн ha-рхивим, ве-эйх банину приса ле-production би-лхицат кафтор ахат бе-шалош дакот. Матхилим.*

Добрый день. Меня зовут [Имя], и сегодня я защищаю инфраструктуру сервиса заказов платформы доставки еды. За 15 минут я покажу вам: как устроена вся система, какие ошибки мы нашли при первом сквозном прогоне платежа, почему все четыре ошибки были не в логике, а на стыках компонентов, и как мы сделали деплой в продакшен одной кнопкой за три минуты. Поехали.

---

## Слайд 2 — Кто я, моя роль (1:00)

התפקיד שלי בפרויקט — Infrastructure Engineer. תכננתי והטמעתי את כל תשתית הענן של Order Service מאפס.

*ha-тафкид шели ба-проект — Infrastructure Engineer. Тихнанти ве-hитмати эт коль таштит ha-анан шель Order Service ме-эфэс.*

Моя роль в проекте — Infrastructure Engineer. Я спроектировал и реализовал всю облачную инфраструктуру Order Service с нуля.

---

מה בדיוק עשיתי: תכננתי ארכיטקטורת serverless על בסיס 11 פונקציות AWS Lambda ב-Python 3.12; בניתי שתי מכונות מצבים Step Functions לאורקסטרציה של יצירת הזמנה ואישור תשלום; הגדרתי HTTP API Gateway עם CORS ושישה endpoints; בניתי צינור CI/CD על GitHub Actions עם אימות OIDC — בלי מפתח IAM אחד ארוך טווח; הטמעתי מודל אבטחה שבו אף סיסמה לא נכנסת לקוד, לוגים, משתני סביבה או git; וכתבתי את כל האינטגרציה עם PayPal REST API מיצירת ההזמנה ועד לכידת התשלום ופרסום אירועי דומיין ל-EventBridge.

*Ма бе-диюк асити: тихнанти архитэктурат serverless аль басис 11 функциот AWS Lambda бе-Python 3.12; банити штей мехонот мацавим Step Functions ле-оркестрация шель йецират hазмана ве-ишур ташлум; hигдарти HTTP API Gateway им CORS ве-шиша endpoints; банити цинор CI/CD аль GitHub Actions им имут OIDC — бли мафтеах IAM эхад арох твах; hитмати модэль автаhа ше-бо аф сисма ло нихнесет ле-код, логим, миштаней свива о git; ве-катавти эт коль ha-интеграция им PayPal REST API ми-йецират ha-hазмана ве-ад лехидат ha-ташлум ве-пирсум ируэй домэйн ле-EventBridge.*

Что именно я сделал: спроектировал serverless-архитектуру на базе 11 AWS Lambda-функций на Python 3.12; построил два Step Functions state machine для оркестрации создания заказа и подтверждения платежа; настроил HTTP API Gateway с CORS и шестью эндпоинтами; собрал CI/CD пайплайн на GitHub Actions с OIDC-аутентификацией — без единого долгоживущего IAM-ключа; реализовал модель безопасности, где ни один пароль не попадает в код, логи, переменные окружения или git; и написал всю интеграцию с PayPal REST API от создания заказа до захвата платежа и публикации доменных событий в EventBridge.

---

בקיצור: בניתי גשר בין קוד לענן, ודאגתי שהגשר הזה לא ייפול.

*Бе-кицур: банити гешер бейн код ла-анан, ве-даагти ше-ha-гешер ha-зе ло йиполь.*

Коротко: я построил мост между кодом и облаком, и сделал так, чтобы этот мост не падал.

---

## Слайд 3 — Архитектура системы (2:00)

לפניכם כל הארכיטקטורה במבט אחד.

*Лефнейхем коль ha-архитэктура бе-мабат эхад.*

Перед вами вся архитектура одним взглядом.

---

משמאל — לקוח: אפליקציה או ווב. הבקשה מגיעה ל-HTTP API Gateway — זו דלת הכניסה שלנו עם CORS. מאחורי הדלת נמצאת Lambda בשם create_order, שמבצעת ולידציה עם Pydantic ומפעילה את מכונת המצבים הראשונה — מכונת יצירת ההזמנה.

*Ми-смоль — лакоах: аппликация о веб. ha-бакаша магиа ле-HTTP API Gateway — зо дэлет ha-книса шелану им CORS. Ме-ахорей ha-дэлет нимцет Lambda ба-шем create_order, ше-мевацэат валидация им Pydantic у-мафъила эт мехонат ha-мацавим ha-ришона — мехонат йецират ha-hазмана.*

Слева — клиент: мобильное приложение или веб. Запрос приходит на HTTP API Gateway — это наша входная дверь с CORS. За дверью стоит Lambda create_order, которая валидирует запрос через Pydantic и запускает первый Step Functions state machine — машину создания заказа.

---

המכונה מעבירה את ההזמנה בארבעה שלבים. שלב ראשון — ValidateCart: הולכים ל-Menu Service ב-HTTP, בודקים מלאי ומחירים. אם העגלה לא תקינה — עוצרים מיד, ההזמנה לא נוצרת. שלב שני — ResolveAddress: מוצאים או יוצרים כתובת למשלוח ב-Postgres. שלב שלישי — CreateOrderStep: מצלמים snapshot של הפריטים, מחשבים סכום, כותבים אטומית לשלוש טבלאות — orders, order_items, order_status_history. שלב רביעי — CreatePaymentSession: יוצרים הזמנת PayPal ומחזירים ללקוח approval_url.

*ha-мехона маавира эт ha-hазмана бе-арбаа шлавим. Шлав ришон — ValidateCart: hолхим ле-Menu Service бе-HTTP, бодким малай у-мехирим. Им ha-агала ло ткина — оцрим мияд, ha-hазмана ло ноцерет. Шлав шени — ResolveAddress: моцим о йоцрим ктовет ле-мишлоах бе-Postgres. Шлав шлиши — CreateOrderStep: мецальмим snapshot шель ha-притим, мехашвим схум, котвим атомит ле-шалош тавлаот — orders, order_items, order_status_history. Шлав ревии — CreatePaymentSession: йоцрим hазманат PayPal у-махзирим ла-лакоах approval_url.*

Машина прогоняет заказ через четыре шага. Шаг первый — ValidateCart: идём в Menu Service по HTTP, проверяем наличие и цены. Если корзина невалидна — останавливаемся сразу, заказ не создаётся. Шаг второй — ResolveAddress: находим или создаём адрес доставки в Postgres. Шаг третий — CreateOrderStep: делаем snapshot позиций, считаем сумму, пишем атомарно в три таблицы — orders, order_items, order_status_history. Шаг четвёртый — CreatePaymentSession: создаём PayPal order и возвращаем клиенту approval_url.

---

הלקוח משלם ב-PayPal. PayPal שולח webhook. ה-webhook מגיע לדלת השנייה של API Gateway, נכנס ל-Lambda paypal_webhook, שמאמתת את החתימה ומפעילה את מכונת המצבים השנייה.

*ha-лакоах мешалем бе-PayPal. PayPal шолеах webhook. ha-webhook магиа ла-дэлет ha-шния шель API Gateway, нихнас ле-Lambda paypal_webhook, ше-меамэтэт эт ha-хатима у-мафъила эт мехонат ha-мацавим ha-шния.*

Клиент платит в PayPal. PayPal шлёт webhook. Webhook приходит на вторую дверь API Gateway, попадает в Lambda paypal_webhook, которая верифицирует подпись и запускает вторую машину состояний.

---

המכונה השנייה — שלושה שלבים: VerifyPayment — משווים סכום ומטבע למה שבבסיס הנתונים, ולוכדים את התשלום אם הוא APPROVED. MarkPaymentResult — מסמנים באופן אידמפוטנטי PAID או FAILED. PublishOrderEvent — מפרסמים אירוע דומיין order.paid ל-EventBridge, כדי ששירותי המשך ידעו על התשלום.

*ha-мехона ha-шния — шлоша шлавим: VerifyPayment — машвим схум у-матбеа ле-ма ше-бе-басис ha-нетуним, ве-лохдим эт ha-ташлум им hу APPROVED. MarkPaymentResult — месамним бе-офен идемпотенти PAID о FAILED. PublishOrderEvent — мефарсемим ируА домэйн order.paid ле-EventBridge, кдей ше-шерутей hемшех йедъу аль ha-ташлум.*

Вторая машина — три шага: VerifyPayment — сверяем сумму и валюту с тем, что в базе, и захватываем платёж если он APPROVED. MarkPaymentResult — идемпотентно помечаем PAID или FAILED. PublishOrderEvent — публикуем доменное событие order.paid в EventBridge, чтобы downstream-сервисы узнали об оплате.

---

בתחתית — Supabase/Postgres: ארבע טבלאות, SQLAlchemy Core, טרנזקציות אטומיות. ו-Secrets Manager — כל הסיסמאות והמפתחות חיים רק שם, ונשלפים פעם אחת ב-cold start של Lambda. אף סיסמה לא מופיעה במשתני סביבה, בלוגים או בקוד.

*Ба-тахтит — Supabase/Postgres: арба тавлаот, SQLAlchemy Core, транзакциот атомийот. Ве-Secrets Manager — коль ha-сисмаот ве-ha-мафтэхот хаим рак шам, ве-нишлафим паам ахат бе-cold start шель Lambda. Аф сисма ло мофиа бе-миштаней свива, ба-логим о ба-код.*

Внизу всего этого — Supabase/Postgres: четыре таблицы, SQLAlchemy Core, атомарные транзакции. И Secrets Manager — все пароли и ключи живут только там и достаются один раз при холодном старте Lambda. Ни один пароль не появляется в переменных окружения, логах или коде.

---

## Слайд 4 — Технологический стек (1:00)

הסטאק שלנו הוא serverless על AWS בלי frameworks.

*ha-стак шелану hу serverless аль AWS бли frameworks.*

Наш стек — это serverless на AWS без фреймворков.

---

Python 3.12. לוולידציה — Pydantic v2. לעבודה מול בסיס הנתונים — SQLAlchemy Core, לא ORM: כותבים SQL גולמי דרך ביטויים, אבל עם הגנה מפני injection. בסיס הנתונים — Supabase, כלומר Postgres מנוהל עם PgBouncer pooler. לקריאות HTTP ל-Menu Service ו-PayPal — httpx.

*Python 3.12. Ле-валидация — Pydantic v2. Ле-авода муль басис ha-нетуним — SQLAlchemy Core, ло ORM: котвим SQL гольми дэрех битуим, аваль им hагана мипней injection. Басис ha-нетуним — Supabase, кломар Postgres менуhаль им PgBouncer pooler. Ле-криот HTTP ле-Menu Service ве-PayPal — httpx.*

Python 3.12. Для валидации — Pydantic v2. Для работы с базой — SQLAlchemy Core, не ORM: пишем сырой SQL через выражения, но с защитой от инъекций. База данных — Supabase, управляемый Postgres с пулером PgBouncer. Для HTTP-вызовов к Menu Service и PayPal — httpx.

---

כל ה-Lambda נארזות דרך סקריפט package_lambdas.py. תלויות משותפות — pydantic, sqlalchemy, psycopg2, httpx — מוצאות ל-Lambda Layer אחד. זה חוסך בערך 50 מגה-בייט לכל פונקציה ומאיץ פריסה.

*Коль ha-Lambda нээразот дэрех скрипт package_lambdas.py. Тлуйот мешутафот — pydantic, sqlalchemy, psycopg2, httpx — муцаот ле-Lambda Layer эхад. Зе хосэх бе-эрех 50 мега-байт ле-холь функциа у-меаиц приса.*

Все Lambda пакуются через скрипт package_lambdas.py. Общие зависимости — pydantic, sqlalchemy, psycopg2, httpx — вынесены в один Lambda Layer. Это экономит примерно 50 мегабайт на каждую функцию и ускоряет деплой.

---

CI/CD — GitHub Actions. מתחברים ל-AWS דרך OIDC: GitHub מקבל credentials זמניים, בלי מפתחות IAM ארוכי טווח ברפוזיטורי. פורמט ולינטר — ruff, רץ על כל push ו-PR. פריסה — workflow אחד של שבעה שלבים, לוקח בערך שלוש דקות.

*CI/CD — GitHub Actions. Митхабрим ле-AWS дэрех OIDC: GitHub мекабель credentials зманиим, бли мафтэхот IAM арухей твах ба-репозитори. Формат ве-линтер — ruff, рац аль коль push ве-PR. Приса — workflow эхад шель шивъа шлавим, локеах бе-эрех шалош дакот.*

CI/CD — GitHub Actions. Аутентифицируемся в AWS через OIDC: GitHub получает временные креденшелы, без долгоживущих IAM-ключей в репозитории. Форматтер и линтер — ruff, запускается на каждом пуше и PR. Деплой — один workflow из семи шагов, занимает около трёх минут.

---

עקרון ארכיטקטוני מרכזי: בלי frameworks. לא Django, לא Flask, לא FastAPI. רק מה שצריך. פחות קוד — פחות באגים — cold start מהיר יותר.

*Икарон архитэктони меркази: бли frameworks. Ло Django, ло Flask, ло FastAPI. Рак ма ше-царих. Пахот код — пахот багим — cold start маhир йотер.*

Главный архитектурный принцип: никаких фреймворков. Ни Django, ни Flask, ни FastAPI. Только то, что нужно. Меньше кода — меньше багов — быстрее холодный старт.

---

## Слайд 5 — Поток создания заказа (1:30)

בואו נעבור על שרשרת יצירת ההזמנה צעד אחר צעד.

*Боу наавор аль шаршерет йецират ha-hазмана цаад ахар цаад.*

Давайте пройдём по цепочке создания заказа шаг за шагом.

---

הלקוח לוחץ «הזמן». הפרונטאנד שולח POST ל-/api/v1/orders עם customer_id, restaurant_id, רשימת פריטים וכתובת אופציונלית. API Gateway מעביר את הבקשה ל-Lambda create_order.

*ha-лакоах лохец «hазмен». ha-фронтэнд шолеах POST ле-/api/v1/orders им customer_id, restaurant_id, решимат притим у-хтовет опционалит. API Gateway маавир эт ha-бакаша ле-Lambda create_order.*

Клиент нажимает «Заказать». Фронтенд шлёт POST на /api/v1/orders с customer_id, restaurant_id, списком позиций и опциональным адресом. API Gateway проксирует запрос на Lambda create_order.

---

create_order — handler דק. הוא עושה בדיוק שלושה דברים: מבצע ולידציה עם סכמת Pydantic — כל השדות נבדקו, שדות עודפים נדחו; מייצר שם הרצה ייחודי בפורמט create-order-<uuid>; ומפעיל את מכונת המצבים דרך boto3 start_execution. הלקוח מקבל 202 Accepted עם executionId. זהו. מכאן המכונה עובדת.

*create_order — handler дак. hу осэ бе-диюк шлоша дварим: мевацеа валидация им схемат Pydantic — коль ha-садот нивдэку, садот одфим нидху; меяцер шем hараца йихуди ба-формат create-order-<uuid>; у-мафъиль эт мехонат ha-мацавим дэрех boto3 start_execution. ha-лакоах мекабель 202 Accepted им executionId. Зэhу. Ми-кан ha-мехона оведет.*

create_order — это тонкий handler. Он делает ровно три вещи: валидирует запрос через Pydantic-схему — все поля проверены, лишние отклонены; генерирует уникальное имя исполнения вида create-order-<uuid>; и запускает state machine через boto3 start_execution. Клиент получает 202 Accepted с executionId. Всё. Дальше работает машина.

---

המכונה מתחילה עם ValidateCart. Lambda validate_order לוקחת עגלה, הולכת ב-HTTP ל-Menu Service ומקבלת מחירים עדכניים וזמינות. אם פריט אינו זמין — מחזירה valid: false, והמכונה מיד נופלת ל-CartInvalidFail. הזמנה לא נוצרה, משאבים לא בוזבזו.

*ha-мехона матхила им ValidateCart. Lambda validate_order локэхат агала, hолехет бе-HTTP ле-Menu Service у-мекабэлет мехирим адканиим ве-зминут. Им прит эйно замин — махзира valid: false, ве-ha-мехона мияд нофелет ле-CartInvalidFail. hазмана ло ноцра, машабим ло бузбезу.*

Машина начинает с ValidateCart. Lambda validate_order берёт корзину, идёт по HTTP в Menu Service и получает актуальные цены и доступность. Если позиция недоступна — возвращает valid: false, и машина сразу падает в CartInvalidFail. Заказ не создан, ресурсы не потрачены.

---

הבא — ResolveAddress: create-or-verify. אם הלקוח שלח ID של כתובת קיימת — בודקים שהכתובת קיימת ושייכת ללקוח הזה. אחרת — יוצרים חדשה. התוצאה נשמרת ב-$.delivery_address.

*ha-ба — ResolveAddress: create-or-verify. Им ha-лакоах шалах ID шель ктовет кайемет — бодким ше-ha-ктовет кайемет ве-шайехет ла-лакоах ha-зе. Ахерет — йоцрим хадаша. ha-тоцаа нишмэрет бе-$.delivery_address.*

Дальше — ResolveAddress: create-or-verify. Если клиент прислал ID существующего адреса — проверяем, что адрес есть и принадлежит этому клиенту. Иначе — создаём новый. Результат кладётся в $.delivery_address.

---

CreateOrderStep — לב התהליך. השרות order_create_service מצלם snapshot: רושם שם ומחיר של כל פריט «כפי שעכשיו». מחשב line_total = מחיר × כמות. מחשב subtotal = סכום כל line_total. יוצר אובייקט Order עם סטטוס PENDING_PAYMENT. ואז order_repository.insert_order מבצע טרנזקציה אטומית: upsert ב-orders, delete+insert ב-order_items, ו-guarded insert ב-order_status_history. אידמפוטנטי.

*CreateOrderStep — лев ha-таhалих. ha-шерут order_create_service мецалем snapshot: рошем шем у-мехир шель коль прит «кфи ше-ахшав». Мехашев line_total = мехир × камут. Мехашев subtotal = схум коль line_total. Йоцер объект Order им статус PENDING_PAYMENT. Ве-аз order_repository.insert_order мевацеа транзакция атомит: upsert бе-orders, delete+insert бе-order_items, ве-guarded insert бе-order_status_history. Идемпотенти.*

CreateOrderStep — сердце всего процесса. Сервис order_create_service делает snapshot: записывает название и цену каждой позиции «как сейчас». Считает line_total = цена × количество. Считает subtotal = сумма всех line_total. Создаёт объект Order со статусом PENDING_PAYMENT. Затем order_repository.insert_order выполняет атомарную транзакцию: upsert в orders, delete+insert в order_items, и guarded insert в order_status_history. Идемпотентно.

---

שלב אחרון — CreatePaymentSession. לוקח order_id, סכום (subtotal) ומטבע, יוצר הזמנת PayPal דרך REST API, כותב רשומה בטבלת payments עם idempotency_key, ומחזיר approval_url. הלקוח יכול ללכת לשלם.

*Шлав ахарон — CreatePaymentSession. Локеах order_id, схум (subtotal) у-матбеа, йоцер hазманат PayPal дэрех REST API, котев рэшума бе-тавлат payments им idempotency_key, у-махзир approval_url. ha-лакоах яхоль лалэхет ле-шалем.*

Последний шаг — CreatePaymentSession. Берёт order_id, сумму (subtotal) и валюту, создаёт PayPal order через REST API, пишет запись в таблицу payments с idempotency_key, и возвращает approval_url. Клиент может идти платить.

---

## Слайд 6 — Поток подтверждения платежа (1:30)

עכשיו החצי השני — מה קורה אחרי שהלקוח שילם ב-PayPal.

*Ахшав ha-хеци ha-шени — ма коре ахарей ше-ha-лакоах шилем бе-PayPal.*

Теперь вторая половина — что происходит после того как клиент заплатил в PayPal.

---

PayPal שולח webhook לנקודת הקצה שלנו. האירוע מגיע ל-API Gateway, שמעביר אותו ל-Lambda paypal_webhook.

*PayPal шолеах webhook ли-некудат ha-каце шелану. ha-эруа магиа ле-API Gateway, ше-маавир ото ле-Lambda paypal_webhook.*

PayPal отправляет webhook на наш эндпоинт. Событие приходит на API Gateway, который проксирует его на Lambda paypal_webhook.

---

paypal_webhook עושה שלושה דברים קריטיים. ראשית: מחלץ כותרות PayPal — PAYPAL-AUTH-ALGO, PAYPAL-CERT-URL, PAYPAL-TRANSMISSION-ID, PAYPAL-TRANSMISSION-SIG, PAYPAL-TRANSMISSION-TIME. שנית: מאמת חתימה דרך PayPalClient.verify_webhook_signature — זו בדיקה קריפטוגרפית שה-webhook באמת מ-PayPal. שלישית: מפענח גוף, מבצע ולידציה עם Pydantic, ומפעיל את מכונת המצבים השנייה — payment-confirmation. PayPal מקבל 200 OK מיד, בלי לחכות לתוצאה.

*paypal_webhook осэ шлоша дварим критиим. Рэшит: мехалец котарот PayPal — PAYPAL-AUTH-ALGO, PAYPAL-CERT-URL, PAYPAL-TRANSMISSION-ID, PAYPAL-TRANSMISSION-SIG, PAYPAL-TRANSMISSION-TIME. Шенит: меамет хатима дэрех PayPalClient.verify_webhook_signature — зо бдика криптографит ше-ha-webhook бе-эмет ми-PayPal. Шлишит: мефанеах гуф, мевацеа валидация им Pydantic, у-мафъиль эт мехонат ha-мацавим ha-шния — payment-confirmation. PayPal мекабель 200 OK мияд, бли лехакот ла-тоцаа.*

paypal_webhook делает три критичные вещи. Первое: извлекает PayPal-заголовки — PAYPAL-AUTH-ALGO, PAYPAL-CERT-URL, PAYPAL-TRANSMISSION-ID, PAYPAL-TRANSMISSION-SIG, PAYPAL-TRANSMISSION-TIME. Второе: верифицирует подпись через PayPalClient.verify_webhook_signature — криптографическая проверка, что webhook действительно от PayPal. Третье: парсит тело, валидирует через Pydantic, и запускает вторую машину состояний — payment-confirmation. PayPal получает 200 OK немедленно.

---

שלב 1 — VerifyPayment. שולף payment_session מהבסיס לפי provider_ref (PayPal order ID). הולך ל-PayPal API: get_order — מקבל סטטוס; אם APPROVED — capture_order (לכידת כספים). capture_order אידמפוטנטי: אם כבר נלכד, PayPal מחזיר ORDER_ALREADY_CAPTURED, ואנו מחשיבים זאת כהצלחה. אחר כך re-fetch והשוואה: amount ו-currency צריכים להתאים למה שבבסיס. השוואה דרך Decimal לדיוק.

*Шлав 1 — VerifyPayment. Шолеф payment_session ме-ha-басис лефи provider_ref (PayPal order ID). hолех ле-PayPal API: get_order — мекабель статус; им APPROVED — capture_order (лехидат ксафим). capture_order идемпотенти: им квар нилькад, PayPal махзир ORDER_ALREADY_CAPTURED, ве-ану махшивим зот ка-hацлаха. Ахарей ках re-fetch ве-haшваа: amount ве-currency црихим леhатим ле-ма ше-ба-басис. haшваа дэрех Decimal ле-диюк.*

Шаг 1 — VerifyPayment. Достаёт payment_session из базы по provider_ref (PayPal order ID). Идёт в PayPal API: get_order — получает статус; если APPROVED — capture_order (захват средств). capture_order идемпотентен: если уже захвачен, PayPal возвращает ORDER_ALREADY_CAPTURED, и мы считаем это успехом. Затем re-fetch и сверка: amount и currency должны совпадать с тем, что в базе. Сравнение через Decimal для точности.

---

שלב 2 — MarkPaymentResult. רישום אידמפוטנטי של התוצאה. אם verified=true — UPDATE אטומי payments SET status='SUCCEEDED' WHERE status='PENDING'. אם כבר SUCCEEDED — מחזיר ALREADY_PAID. אם verified=false — מסמן FAILED. בכל מקרה — בטוח להרצה חוזרת.

*Шлав 2 — MarkPaymentResult. Ришум идемпотенти шель ha-тоцаа. Им verified=true — UPDATE атоми payments SET status='SUCCEEDED' WHERE status='PENDING'. Им квар SUCCEEDED — махзир ALREADY_PAID. Им verified=false — месамен FAILED. Бе-холь микрэ — батуах ле-hараца хозэрет.*

Шаг 2 — MarkPaymentResult. Идемпотентная запись результата. Если verified=true — атомарный UPDATE payments SET status='SUCCEEDED' WHERE status='PENDING'. Если уже SUCCEEDED — возвращает ALREADY_PAID. Если verified=false — помечает FAILED. В любом случае — безопасно для повтора.

---

שלב 3 — PublishOrderEvent. מפרסם אירוע דומיין ל-EventBridge. אם status הוא PAID או ALREADY_PAID — אירוע order.paid. אחרת — order.payment_failed. כשל בפרסום לא מחזיר את התשלום לאחור: הכסף כבר בבסיס, האירוע ניתן לשליחה חוזרת.

*Шлав 3 — PublishOrderEvent. Мефарсем эруа домэйн ле-EventBridge. Им статус hу PAID о ALREADY_PAID — эруа order.paid. Ахерет — order.payment_failed. Кешель бе-пирсум ло махзир эт ha-ташлум ле-ахор: ha-кесеф квар ба-басис, ha-эруа нитан ли-шлиха хозэрет.*

Шаг 3 — PublishOrderEvent. Публикует доменное событие в EventBridge. Если статус PAID или ALREADY_PAID — событие order.paid. Иначе — order.payment_failed. Ошибка публикации не откатывает платёж: деньги уже в базе, событие можно переотправить позже.

---

כל השרשרת אידמפוטנטית מקצה לקצה. webhook חוזר? capture_order יגיד «כבר נלכד», mark_payment_result יגיד «כבר שולם», publish_order_event יפרסם order.paid שוב. לא יהיו כפילויות תשלום.

*Коль ha-шаршерет идемпотентит ми-каце ле-каце. webhook хозер? capture_order ягид «квар нилькад», mark_payment_result ягид «квар шулам», publish_order_event ефарсем order.paid шув. Ло йиhью кфилуйот ташлум.*

Вся цепочка идемпотентна от начала до конца. Повторный webhook? capture_order скажет «уже захвачен», mark_payment_result скажет «уже оплачен», publish_order_event опубликует order.paid ещё раз. Дублей платежей не будет.

---

## Слайд 7 — История: 4 дефекта первого E2E-прогона (2:30)

זו השקופית המרכזית של כל ההגנה. ב-26 ביולי 2026 הרצנו לראשונה תשלום מקצה לקצה ב-sandbox — מלחיצת כפתור ועד רשומת SUCCEEDED בבסיס. ומצאנו ארבעה כשלים.

*Зо ha-шкофит ha-мерказит шель коль ha-hагана. Бе-26 бе-юли 2026 hэрацну ла-ришона ташлум ми-каце ле-каце бе-sandbox — ми-лхицат кафтор ве-ад рэшумат SUCCEEDED ба-басис. У-мацану арбаа кшалим.*

Это центральный слайд всей защиты. 26 июля 2026 года мы провели первый сквозной прогон платежа в sandbox — от нажатия кнопки до записи SUCCEEDED в базе. И нашли четыре дефекта.

---

חשוב: אף אחד מהארבעה לא היה באג לוגי בקוד. כל הארבעה — בתפרים שבין הרכיבים. קונפיגורציה והרשאות.

*Хашув: аф эхад ме-ha-арбаа ло hайа баг логи ба-код. Коль ha-арбаа — ба-тфарим ше-бейн ha-рхивим. Конфигурация ве-hаршаот.*

Важно: ни один из четырёх не был логической ошибкой в коде. Все четыре — на стыках между компонентами. Конфигурация и разрешения.

---

כשל ראשון: database user mismatch. Supabase משתמש ב-PgBouncer pooler שדורש ששם משתמש בסיס הנתונים יכיל סיומת .project-ref. בסוד שלנו היו סיסמה, host, מסד נתונים — אבל שם המשתמש הגיע ללא הסיומת. תוצאה: FATAL: EAUTHQUERY user not found in the database. ה-Lambda נפלה בשאילתת SQL הראשונה. זה לא באג בקוד — מחרוזת החיבור נבנתה נכון, אבל הערך בתוך הסוד לא היה מה שה-pooler ציפה.

*Кешель ришон: database user mismatch. Supabase миштамеш бе-PgBouncer pooler ше-дореш ше-шем миштамеш басис ha-нетуним яхиль сйомет .project-ref. Ба-сод шелану hайу сисма, host, масэд нетуним — аваль шем ha-миштамеш hигиа лело ha-сйомет. Тоцаа: FATAL: EAUTHQUERY user not found in the database. ha-Lambda нафла би-шээлат SQL ha-ришона. Зе ло баг ба-код — махрозет ha-хибур нивнета нахон, аваль ha-эрех бе-тох ha-сод ло hайа ма ше-ha-pooler ципа.*

Дефект первый: database user mismatch. Supabase использует PgBouncer-пулер, который требует, чтобы имя пользователя базы данных включало суффикс .project-ref. В нашем секрете пароль был, хост был, база была, а имя пользователя пришло без суффикса. Результат: FATAL: EAUTHQUERY user not found in the database. Лямбда падала при первом же SQL-запросе. Это не баг в коде — connection string собирался правильно, но значение внутри секрета было не тем, что ждал пулер.

---

כשל שני: מפתחות PayPal לא תקניים. מפתחות PayPal היו קיימים בסוד — בדיקת הנוכחות עברה. אבל הערכים שלהם לא היו שמישים. הפונקציה _get_config ראתה מפתחות, לא ירדה ל-fallback למשתני סביבה, והעבירה credentials לא תקניים ל-PayPal API. PayPal API דחה אותם כצפוי. שוב — לא באג בקוד. הערכים בסוד היו שגויים.

*Кешель шени: мафтэхот PayPal ло ткиниим. Мафтэхот PayPal hайу каямим ба-сод — бдикат ha-нохехут авра. Аваль ha-арахим шелаhем ло hайу шмишим. ha-функция _get_config раата мафтэхот, ло ярда ле-fallback ле-миштаней свива, ве-ha-авира credentials ло ткиниим ле-PayPal API. PayPal API даха отам ка-цафуй. Шув — ло баг ба-код. ha-арахим ба-сод hайу шгуим.*

Дефект второй: невалидные PayPal-ключи. Ключи PayPal присутствовали в секрете — проверка на наличие проходила. Но их значения были нерабочими. Функция _get_config видела ключи, не шла в fallback на переменные окружения, и передавала невалидные креденшелы в PayPal API. PayPal API ожидаемо их отклонял. Опять не баг в коде — значения в секрете были неправильными.

---

כשל שלישי: מחרוזת חיבור פגומה. כש-DATABASE_URL היה חסר, המנוע הרכיב DSN משדות נפרדים: DB_HOST, DB_USER, DB_PASS, DB_NAME, DB_PORT. אבל אחד השדות הגיע עם ערך שגוי, ומחרוזת החיבור שהורכבה הייתה לא תקנית תחבירית. השגיאה צפה מאוחר ועם הודעה לא אינפורמטיבית. לא באג בלוגיקת הרכבת המחרוזת — באג בנתונים שמהם היא הורכבה.

*Кешель шлиши: махрозет хибур пгума. Ка-ше-DATABASE_URL hайа хасер, ha-маноа hиркив DSN ми-садот нифрадим: DB_HOST, DB_USER, DB_PASS, DB_NAME, DB_PORT. Аваль эхад ha-садот hигиа им эрех шагуй, у-махрозет ha-хибур ше-hуркева hайта ло ткинит тахбирит. ha-шгиа цафа меухар ве-им hодаа ло информативит. Ло баг ба-логикат hаркават ha-махрозет — баг ба-нетуним ше-меhем hи hуркева.*

Дефект третий: malformed connection string. Когда DATABASE_URL отсутствовал, движок собирал DSN из отдельных полей: DB_HOST, DB_USER, DB_PASS, DB_NAME, DB_PORT. Но одно из полей пришло с неправильным значением, и собранная строка подключения была синтаксически неверной. Ошибка всплывала поздно и с неинформативным сообщением. Не баг в логике сборки строки — баг в данных, из которых она собиралась.

---

כשל רביעי: חסרה הרשאת IAM events:PutEvents. Lambda publish_order_event ניסתה לפרסם אירוע ל-EventBridge, אבל execution role שלה לא כללה פוליסה ל-events:PutEvents על event bus ספציפית. AccessDeniedException. התשלום סומן כ-SUCCEEDED, אבל שירותי המשך לא קיבלו התראה. לא באג בקוד הפרסום — חוסר בפוליסת IAM.

*Кешель ревии: хасера hаршаат IAM events:PutEvents. Lambda publish_order_event ниса лефарсем эруа ле-EventBridge, аваль execution role шела ло кальла полиса ле-events:PutEvents аль event bus специфит. AccessDeniedException. ha-ташлум суман ка-SUCCEEDED, аваль шерутей ha-hемшех ло киблу hатраа. Ло баг ба-код ha-пирсум — хосер ба-полисат IAM.*

Дефект четвёртый: отсутствие IAM-разрешения events:PutEvents. Lambda publish_order_event пыталась опубликовать событие в EventBridge, но её execution role не имела политики на events:PutEvents для конкретной event bus. AccessDeniedException. Платёж был замаркирован как SUCCEEDED, но downstream-сервисы не получили уведомление. Не баг в коде публикации — пробел в IAM-политике.

---

מה למדנו מזה? כלל זהב: מערכות מורכבות נשברות בתפרים, לא בתוך הרכיבים. הקוד היה נכון. הקונפיגורציה וההרשאות — לא. אחרי זה הוספנו בדיקות, ונסרוק סודות, ותיעדנו פוליסות IAM. אבל השיעור עצמו — הוא החשוב ביותר בכל ההגנה.

*Ма ламадну ми-зе? Клаль заhав: маархот муркавот нишбарот ба-тфарим, ло бе-тох ha-рхивим. ha-код hайа нахон. ha-конфигурация ве-ha-hаршаот — ло. Ахарей зе hосафну бдикот, ве-нисрок содот, ве-тиюдну полисот IAM. Аваль ha-шиур ацмо — hу ha-хашув бе-йотер бе-холь ha-hагана.*

Что мы вынесли из этого? Золотое правило: сложные системы ломаются на стыках, а не внутри компонентов. Код был правильный. Конфигурация и разрешения — нет. После этого мы добавили проверки, и секрет-сканнер, и документировали IAM-политики. Но сам урок — самый важный во всей защите.

---

## Слайд 8 — Безопасность: Secrets Manager, Least-Privilege IAM (2:00)

האבטחה בפרויקט הזה בנויה על שלושה עקרונות.

*ha-авитаха ба-проект ha-зе бнуя аль шлоша икаронот.*

Безопасность в этом проекте построена на трёх принципах.

---

עקרון ראשון: אף סיסמה לעולם לא נכנסת לקוד, לוגים, משתני סביבה או git. ממומש דרך AWS Secrets Manager. ב-GitHub Secrets שמור רק SERVICE_SECRET_ARN — זו כתובת הכספת, לא תוכנה. במשתני הסביבה של Lambda — גם רק ARN. כש-Lambda עולה cold start, המודול secrets.py קורא פעם אחת get_secret_value, מקבל JSON עם סיסמאות, ושומר במטמון בזיכרון התהליך. קריאות חמות משתמשות במטמון. ערך הסוד לא עוזב פיזית את זיכרון העבודה של קונטיינר Lambda.

*Икарон ришон: аф сисма ле-олам ло нихнесет ле-код, логим, миштаней свива о git. Мемумаш дэрех AWS Secrets Manager. Бе-GitHub Secrets шамур рак SERVICE_SECRET_ARN — зо ктовет ha-касэфет, ло тохна. Бе-миштаней ha-свива шель Lambda — гам рак ARN. Ка-ше-Lambda ола cold start, ha-модуль secrets.py корэ паам ахат get_secret_value, мекабель JSON им сисмаот, ве-шомер ба-митмон бе-зикарон ha-таhалих. Криот хамот миштамшот ба-митмон. Эрех ha-сод ло озев физит эт зикарон ha-авода шель контейнер Lambda.*

Принцип первый: ни один пароль никогда не попадает в код, логи, переменные окружения или git. Реализовано через AWS Secrets Manager. В GitHub Secrets хранится только SERVICE_SECRET_ARN — это адрес сейфа, не его содержимое. В переменных окружения Lambda — тоже только ARN. Когда Lambda стартует холодная, модуль secrets.py один раз вызывает get_secret_value, получает JSON с паролями, и кэширует в памяти процесса. Тёплые вызовы используют кэш. Значение секрета физически не покидает оперативную память контейнера Lambda.

---

עקרון שני: least privilege IAM. כל פוליסה ממוקדת למשאב ספציפי, לא לכוכבית. ל-deployer יש הרשאה ליצור ולעדכן Lambda, לפרוס state machines, להעביר execution role — וזהו. ל-Lambda execution role יש הרשאה לקרוא סוד אחד ספציפי (לפי ARN) ולכתוב ל-CloudWatch Logs. עבור paypal_webhook — בנוסף states:StartExecution, אבל רק על מכונת מצבים אחת ספציפית. עבור publish_order_event — events:PutEvents על event bus אחת ספציפית. בלי כוכביות ב-Resource.

*Икарон шени: least privilege IAM. Коль полиса мемукедет ле-машаб специфи, ло ле-кохавит. Ле-deployer еш hаршаа лицор у-леадкен Lambda, лифрос state machines, леhаавир execution role — ве-зэhу. Ле-Lambda execution role еш hаршаа ликро сод эхад специфи (лефи ARN) ве-лихтов ле-CloudWatch Logs. Авор paypal_webhook — бе-носаф states:StartExecution, аваль рак аль мехонат мацавим ахат специфит. Авор publish_order_event — events:PutEvents аль event bus ахат специфит. Бли кохавиёт бе-Resource.*

Принцип второй: least privilege IAM. Каждая политика заскоуплена на конкретный ресурс, а не на звёздочку. Деплоер имеет право создавать и обновлять Lambda-функции, деплоить state machines, пропускать execution role — и всё. Lambda execution role имеет право читать один конкретный секрет (по ARN) и писать в CloudWatch Logs. Для paypal_webhook — дополнительно states:StartExecution, но только на одну конкретную машину состояний. Для publish_order_event — events:PutEvents на одну конкретную event bus. Ни одной звёздочки в Resource.

---

עקרון שלישי: הגנה ברמת CI/CD. כל push ו-pull request עובר ruff check ו-ruff format --diff. זה מונע דחיפת קוד עם שגיאות תחביר או הפרות סגנון. בנוסף, CI מאמת ASL JSON לפני פריסה — אם מכונת מצבים שבורה תחבירית, הפריסה לא תעבור. בעתיד נוסיף גם סורק סודות ב-CI שיחפש מפתחות וטוקנים מוקלדים בקוד.

*Икарон шлиши: hагана бе-рамат CI/CD. Коль push ве-pull request овер ruff check ве-ruff format --diff. Зе монеа дхифат код им шгиот тахбир о hафарот сигнон. Бе-носаф, CI меамэн ASL JSON лифней приса — им мехонат мацавим швура тахбирит, ha-приса ло таавор. Ба-атид носим гам сорэк содот ба-CI ше-йехапес мафтэхот ве-токеним мукладим ба-код.*

Принцип третий: защита на уровне CI/CD. Каждый push и pull request проходит ruff check и ruff format --diff. Это не даёт запушить код с синтаксическими ошибками или нарушениями стиля. Кроме того, CI валидирует ASL JSON перед деплоем — если state machine сломана синтаксически, деплой не пройдёт. В будущем добавим также секрет-сканнер в CI для поиска захардкоженных ключей и токенов в коде.

---

מה שהיינו מוסיפים עוד: סורק סודות אוטומטי ב-CI (חיפוש מפתחות וטוקנים מוקלדים בקוד) וסריקה אוטומטית של פוליסות IAM לאיתור הרשאות עודפות. אבל הבסיס הנוכחי כבר מונע את התרחישים המסוכנים ביותר: סיסמה לא תדלוף דרך לוגים, ENV או git.

*Ма ше-hайину мосифим од: сорэк содот отомати бе-CI (хипус мафтэхот ве-токеним мукладим ба-код) ве-срика отоматит шель полисот IAM ле-итур hаршаот одфот. Аваль ha-басис ha-нохехи квар монеа эт ha-тарhишим ha-месуканим бе-йотер: сисма ло тидлоф дэрех логим, ENV о git.*

Что бы мы ещё добавили: автоматический секрет-сканнер в CI (поиск захардкоженных ключей и токенов в коде) и автоматическое сканирование IAM-политик на предмет избыточных разрешений. Но текущий фундамент уже исключает самые опасные сценарии: пароль не утечёт через логи, ENV или git.

---

## Слайд 9 — CI/CD: Push в продакшен за ~3 минуты (1:00)

צינור הפריסה שלנו הוא קובץ אחד: .github/workflows/deploy-step-functions.yml.

*Цинор ha-приса шелану hу ковец эхад: .github/workflows/deploy-step-functions.yml.*

Наш деплой-пайплайн — это один файл: .github/workflows/deploy-step-functions.yml.

---

טריגרים: push ל-main או deploy, או הרצה ידנית דרך workflow_dispatch. אימות דרך OIDC — GitHub Actions מקבל טוקן זמני מ-AWS, בלי מפתחות ארוכי טווח.

*Тригерим: push ле-main о deploy, о hараца яднит дэрех workflow_dispatch. Имут дэрех OIDC — GitHub Actions мекабель токен змани ми-AWS, бли мафтэхот арухей твах.*

Триггеры: push в main или deploy, либо ручной запуск через workflow_dispatch. Аутентификация через OIDC — GitHub Actions получает временный токен от AWS, без долгоживущих ключей.

---

שבעה שלבים. 1 — Validate ASL: בדיקת JSON של שתי מכונות המצבים. 2 — Package: package_lambdas.py מייצר layer.zip ו-11 זיפי Lambda. 3 — Publish Lambda Layer. 4 — Deploy Lambdas: 11 פונקציות — create או update, wait, מיזוג משתני סביבה עם SERVICE_SECRET_ARN, התקנת layer. 5 — Wire HTTP API Gateway: CORS + 3 routes. 6 — Render ASL: jq walk מחליף placeholders ב-ARN אמיתיים, create/update של שתי מכונות מצבים. 7 — Set ORDER_CREATION_SM_ARN על create_order Lambda. סיכום Deployment Summary ב-GitHub Step Summary.

*Шивъа шлавим. 1 — Validate ASL: бдикат JSON шель штей мехонот ha-мацавим. 2 — Package: package_lambdas.py меяцер layer.zip ве-11 зипей Lambda. 3 — Publish Lambda Layer. 4 — Deploy Lambdas: 11 функциот — create о update, wait, мизуг миштаней свива им SERVICE_SECRET_ARN, hатканат layer. 5 — Wire HTTP API Gateway: CORS + 3 routes. 6 — Render ASL: jq walk махлиф placeholders бе-ARN амитиим, create/update шель штей мехонот мацавим. 7 — Set ORDER_CREATION_SM_ARN аль create_order Lambda. Сикум Deployment Summary бе-GitHub Step Summary.*

Семь шагов. 1 — Validate ASL: проверяем JSON обеих state machine. 2 — Package: package_lambdas.py создаёт layer.zip и 11 лямбда-зипов. 3 — Publish Lambda Layer. 4 — Deploy Lambdas: 11 функций — create или update, wait, merge переменных окружения с SERVICE_SECRET_ARN, установка слоя. 5 — Wire HTTP API Gateway: CORS + 3 маршрута. 6 — Render ASL: jq walk заменяет плейсхолдеры на реальные ARN'ы, create/update двух state machines. 7 — Set ORDER_CREATION_SM_ARN на create_order Lambda. Итог — Deployment Summary в GitHub Step Summary.

---

כל הצינור אידמפוטנטי: אפשר להריץ עשר פעמים, התוצאה תהיה זהה. שלוש דקות מ-push לפרודקשן.

*Коль ha-цинор идемпотенти: эфшар леhариц эсер паамим, ha-тоцаа тиhье зеhа. Шалош дакот ми-push ле-продакшн.*

Весь пайплайн идемпотентен: можно перезапустить хоть десять раз, результат будет тот же. Три минуты от пуша до прода.

---

## Слайд 10 — Отказоустойчивость (1:00)

שמונה תרחישי כשל, ארבעה עקרונות שחזור. המטריצה המלאה נמצאת ב-INFRA-ENGINEER-OVERVIEW.md.

*Шмонэ тарhишей кешель, арбаа икаронот шихзур. ha-матрица ha-млеа нимцет бе-INFRA-ENGINEER-OVERVIEW.md.*

Восемь сценариев отказа, четыре принципа восстановления. Полная матрица — в INFRA-ENGINEER-OVERVIEW.md.

---

Postgres נופל: SQLAlchemy זורק OperationalError, Step Functions Catch תופס States.ALL, מנסה שוב ב-backoff מעריכי 1→2→4 שניות. כשהבסיס עולה — upsert עם ON CONFLICT לא מייצר כפילויות.

*Postgres нофель: SQLAlchemy зорэк OperationalError, Step Functions Catch тофес States.ALL, менасэ шув бе-backoff маарихи 1→2→4 шниёт. Ка-ше-ha-басис оле — upsert им ON CONFLICT ло меяцер кфилют.*

Postgres упал: SQLAlchemy бросает OperationalError, Step Functions Catch ловит States.ALL, повторяет с экспоненциальным backoff 1→2→4 секунды. Когда база поднимается — идемпотентный ON CONFLICT upsert не плодит дубли.

---

PayPal API timeout: אם בשלב create_payment_session — ההזמנה נשארת PENDING_PAYMENT, לקוח יכול לשלוח שוב POST /orders. אם ב-verify_payment — PayPal ישלח webhook שוב.

*PayPal API timeout: им бе-шлав create_payment_session — ha-hазмана нишъэрет PENDING_PAYMENT, лакоах яхоль лишлоах шув POST /orders. Им бе-verify_payment — PayPal йишлах webhook шув.*

PayPal API таймаут: если на create_payment_session — заказ остаётся PENDING_PAYMENT, клиент может повторить POST /orders. Если на verify_payment — PayPal перешлёт webhook.

---

Menu Service לא זמין: validate_order תופס שגיאה, מחזיר valid: false, מכונה עוצרת Gracefully ב-CartInvalidFail. מערכת לא נופלת, הזמנות לא נוצרות זמנית.

*Menu Service ло замин: validate_order тофес шгиа, махзира valid: false, мехона оцэрет Gracefully бе-CartInvalidFail. Маарехет ло нофелет, hазманот ло ноцрот зманит.*

Menu Service недоступен: validate_order ловит ошибку, возвращает valid: false, машина gracefully завершает CartInvalidFail. Система не падает, заказы временно не создаются.

---

webhook כפול: capture_order → ORDER_ALREADY_CAPTURED, mark_payment_result → ALREADY_PAID. אפס כפילויות תשלום.

*webhook кафуль: capture_order → ORDER_ALREADY_CAPTURED, mark_payment_result → ALREADY_PAID. Эфэс кфилют ташлум.*

Дубликат webhook: capture_order → ORDER_ALREADY_CAPTURED, mark_payment_result → ALREADY_PAID. Ноль дублей платежа.

---

Secrets Manager לא זמין: Lambda חמות ממשיכות לעבוד על מטמון. cold start נופל עם CONFIGURATION_ERROR. פגיעה חלקית, לא כשל מוחלט.

*Secrets Manager ло запин: Lambda хамот мамшихот лаавод аль митмон. cold start нофель им CONFIGURATION_ERROR. Пгиа хелькит, ло кешель мухлат.*

Secrets Manager недоступен: тёплые Lambda продолжают работать на кэше. Холодные старты падают с CONFIGURATION_ERROR. Частичная деградация, не полный отказ.

---

EventBridge לא זמין: תשלום כבר מסומן בבסיס. אירוע ניתן לשליחה חוזרת לפי payment_status='SUCCEEDED'.

*EventBridge ло запин: ташлум квар месуман ба-басис. Эруа нитан ли-шлиха хозэрет лефи payment_status='SUCCEEDED'.*

EventBridge недоступен: платёж уже замаркирован в базе. Событие можно переотправить по payment_status='SUCCEEDED'.

---

עקרון מפתח: defense in depth. Pydantic validation → Step Functions Catch → CloudWatch Alarm. שלוש שכבות הגנה על כל בקשה.

*Икарон мафтеах: defense in depth. Pydantic validation → Step Functions Catch → CloudWatch Alarm. Шалош шхавот hагана аль коль бакаша.*

Ключевой принцип: defence in depth. Pydantic валидация → Step Functions Catch → CloudWatch Alarm. Три уровня защиты на каждый запрос.

---

## Слайд 11 — Выводы и что дальше (1:00)

המסקנה המרכזית של ההגנה הזו — ושל כל הפרויקט: **מערכות מורכבות נשברות בתפרים שבין הרכיבים, לא בתוכם.**

*ha-маскана ha-мерказит шель ha-hагана ha-зо — ве-шель коль ha-проект: маархот муркавот нишбарот ба-тфарим ше-бейн ha-рхивим, ло бе-тохам.*

Главный вывод этой защиты — и всего проекта: **сложные системы ломаются на стыках между компонентами, а не внутри них.**

---

ארבעת הכשלים שמצאנו בהרצת E2E הראשונה — אף אחד לא היה באג לוגי. כל הארבעה — קונפיגורציה והרשאות: סיומת משתמש בבסיס נתונים, מפתחות PayPal לא תקניים, מחרוזת חיבור שבורה, פוליסת IAM חסרה. בדיוק בגלל זה בניתי את התשתית סביב שלוש הגנות: Secrets Manager שסיסמאות לא ידלפו, least-privilege IAM שהרשאות יהיו מפורשות, ו-CI/CD עם ולידציה על כל push.

*Арбаат ha-кшалим ше-мацану бе-hарацат E2E ha-ришона — аф эхад ло hайа баг логи. Коль ha-арбаа — конфигурация ве-hаршаот: сйомет миштамеш бе-басис нетуним, мафтэхот PayPal ло ткиниим, махрозет хибур швура, полисат IAM хасера. Би-диюк би-глаль зе банити эт ha-таштит савив шалош hаганот: Secrets Manager ше-сисмаот ло йедалфу, least-privilege IAM ше-hаршаот йиhью мефорашот, ве-CI/CD им валидация аль коль push.*

Четыре дефекта первого E2E-прогона — ни один не был логической ошибкой. Все четыре — конфигурация и разрешения: суффикс пользователя БД, невалидные ключи PayPal, кривая строка подключения, отсутствующая IAM-политика. Именно поэтому я построил инфраструктуру вокруг трёх защит: Secrets Manager чтобы пароли не утекали, least-privilege IAM чтобы разрешения были явными, и CI/CD с валидацией на каждом пуше.

---

מה הלאה: JWT authorizer על API Gateway, כי כרגע ה-endpoints פתוחים. מימוש cancel_order ו-get_order_status. עיבוד אירועים נכנסים מ-Delivery Service. דשבורדים והתראות CloudWatch — ארכיטקטורת הניטור מתוארת ומוכנה להגדרה. בדיקות עומס.

*Ма hалъа: JWT authorizer аль API Gateway, ки ка-рэга ha-endpoints птухим. Мимуш cancel_order ве-get_order_status. Ибуд эруим нихнасим ми-Delivery Service. Дашбордим ве-hатраот CloudWatch — архитэктурат ha-нитур метуэрет у-мухана ле-hагдара. Бдикот омэс.*

Что дальше: JWT-авторизатор на API Gateway (сейчас эндпоинты открыты). Реальные cancel_order и get_order_status. Обработка входящих событий от Delivery Service. CloudWatch дашборды и алерты — архитектура мониторинга описана и готова к настройке. Нагрузочное тестирование.

---

אבל הבסיס מוכן. 11 Lambda, 2 מכונות מצבים, 4 טבלאות Postgres, תהליך תשלום PayPal מלא, CI/CD תוך שלוש דקות. והכי חשוב — ארכיטקטורה שלא נשברת סתם, כי התפרים מוגנים.

*Аваль ha-басис мухан. 11 Lambda, 2 мехонот мацавим, 4 тавлаот Postgres, таhалих ташлум PayPal мале, CI/CD тох шалош дакот. Ве-ha-хи хашув — архитэктура ше-ло нишбэрет стам, ки ha-тфарим муганим.*

Но фундамент готов. 11 Lambda, 2 state machines, 4 таблицы Postgres, полный платёжный флоу PayPal, CI/CD за три минуты. И главное — архитектура, которая не ломается на ровном месте, потому что стыки защищены.

---

תודה. אני מוכן לענות על שאלותיכם.

*Тода. Ани мухан лаанот аль шээлотейхем.*

Спасибо. Я готов ответить на ваши вопросы.
