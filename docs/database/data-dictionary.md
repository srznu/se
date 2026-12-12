# فرهنگ دادهٔ کتابخانهٔ دانشگاه | نسخهٔ ۱.۰

دو بخش این سند به دو پرسش پاسخ می‌دهند. بخش اول محل نگهداری داده را طبق پیوست د [SRS](../../SRS_README.md) نشان می‌دهد. بخش دوم نام و نوع فیلدها را هنگام تبادل JSON طبق [OpenAPI](../api/openapi.yaml) مشخص می‌کند. مبنای رفتار، [قواعد کسب‌وکار](../requirements/business-rules.md) و [معیارهای پذیرش](../requirements/acceptance-criteria.md) است.

## ذخیره‌سازی در SQLite

نام جدول‌ها و ستون‌ها از پیوست د است. نوع، الزام و قیود اجرایی زیر پیشنهاد طراحی برای نسخهٔ هدف‌اند. سند حاضر مهاجرت پایگاه داده انجام نمی‌دهد. همهٔ ستون‌ها به‌جز موارد صریحاً تهی‌پذیر مقدار می‌خواهند. پیش‌فرض‌ها مقادیر اولیهٔ دامنه‌اند. برای بقیه، برنامه مقدار را تأمین می‌کند.

شناسهٔ داخلی عدد صحیح مثبت است. مقدار منطقی در SQLite با صفر و یک و در JSON با false و true بیان می‌شود. تاریخ‌ها روز تقویمی معتبر به صورت YYYY-MM-DD هستند. شمارهٔ دانشجویی و شابک متن‌اند تا صفرهای ابتدایی حفظ شوند. طول ثابت یا سقف دلخواه برای متن تعریف نشده است.

### مدیر واحد · `manager`

| ستون | نوع | معنا و قید |
|---|---|---|
| `username` | TEXT | نام ورود یکتا در همان نقش، همراه نقش هویت حساب را مشخص می‌کند |
| `password` | TEXT | فقط هش نمک‌دار همراه اطلاعات لازم برای بررسی رمز، ممنوع در پاسخ و لاگ |

### دانشجویان · `students`

| ستون | نوع | معنا و قید |
|---|---|---|
| `id` | INTEGER کلید اصلی | شناسهٔ داخلی یکتای رکورد، تولید سامانه |
| `username` | TEXT | نام ورود یکتا در همان نقش، همراه نقش هویت حساب را مشخص می‌کند |
| `password` | TEXT | فقط هش نمک‌دار همراه اطلاعات لازم برای بررسی رمز، ممنوع در پاسخ و لاگ |
| `name` | TEXT | نام نمایشی صاحب حساب، فقط برای کاربر مجاز |
| `student_id` | TEXT | studentNumber، شمارهٔ دانشگاهی دانشجو، مستقل از کلید داخلی |
| `active` | INTEGER | وضعیت فعالیت دانشجو، آغاز ۱، صفر مانع درخواست جدید است |

### کارمندان · `employees`

| ستون | نوع | معنا و قید |
|---|---|---|
| `id` | INTEGER کلید اصلی | شناسهٔ داخلی یکتای رکورد، تولید سامانه |
| `username` | TEXT | نام ورود یکتا در همان نقش، همراه نقش هویت حساب را مشخص می‌کند |
| `password` | TEXT | فقط هش نمک‌دار همراه اطلاعات لازم برای بررسی رمز، ممنوع در پاسخ و لاگ |
| `name` | TEXT | نام نمایشی صاحب حساب، فقط برای کاربر مجاز |
| `active` | INTEGER | پرچم فعالیت کارمند، مقدار اولیه و اثر آن در SRS مشخص نشده است |
| `books_registered` | INTEGER | registered، شمار نسخه‌های ثبت‌شده، آغاز صفر و همیشه نامنفی |
| `books_loaned_out` | INTEGER | approved، شمار تأییدهای موفق، آغاز صفر و همیشه نامنفی |
| `books_received` | INTEGER | received، شمار دریافت‌های موفق، آغاز صفر و همیشه نامنفی |

### نسخه‌های فیزیکی · `books`

| ستون | نوع | معنا و قید |
|---|---|---|
| `id` | INTEGER کلید اصلی | شناسهٔ داخلی یکتای رکورد، تولید سامانه |
| `title` | TEXT | عنوان قابل جست‌وجو |
| `author` | TEXT | نام نویسنده، تطبیق جزئی |
| `publication_year` | INTEGER | year، سال نشر مثبت با تطبیق دقیق |
| `isbn` | TEXT | شابک، تکرار بین نسخه‌ها مجاز است |
| `registered_by` | INTEGER | ارجاع به employees.id کارمند ثبت‌کننده |

### درخواست‌های امانت · `loan_requests`

| ستون | نوع | معنا و قید |
|---|---|---|
| `id` | INTEGER کلید اصلی | شناسهٔ داخلی یکتای رکورد، تولید سامانه |
| `student_id` | INTEGER | ارجاع به students.id، در API با نام کاربری student نمایش داده می‌شود |
| `book_id` | INTEGER | bookId، ارجاع به books.id نسخهٔ فیزیکی |
| `start_date` | TEXT | start، آغاز بازهٔ انتخابی دانشجو |
| `end_date` | TEXT | end، سررسید برابر یا پس از آغاز |
| `approved` | INTEGER | آغاز صفر برای درخواست در انتظار، پس از تأیید یک |

### امانت‌ها · `loans`

| ستون | نوع | معنا و قید |
|---|---|---|
| `id` | INTEGER کلید اصلی | شناسهٔ داخلی یکتای رکورد، تولید سامانه |
| `student_id` | INTEGER | ارجاع به students.id، در API با نام کاربری student نمایش داده می‌شود |
| `book_id` | INTEGER | bookId، ارجاع به books.id نسخهٔ فیزیکی |
| `approved_by` | INTEGER | ارجاع به employees.id تأییدکننده، نام کاربری در approvedBy |
| `start_date` | TEXT | start، آغاز بازهٔ انتخابی دانشجو |
| `end_date` | TEXT | end، سررسید برابر یا پس از آغاز |
| `return_date` | TEXT | returned، تهی تا دریافت و سپس تاریخ روز دریافت |

## پیوند داده‌ها و تفاوت با طرح فعلی

- برای نمونه، دانشجو با کلید داخلی ۱۲ و شمارهٔ دانشگاهی ۰۰۴۲ در جدول درخواست‌ها با عدد ۱۲ ثبت می‌شود. در پاسخ درخواست، فیلد student نام کاربری اوست. در مسیرهای API نیز u نام صاحب توکن و s نام دانشجوی هدف است.
- برای نسخهٔ ۷، درخواست ۳۱ و امانت ۴۵ سه شناسهٔ مستقل داریم. در تأیید از ۳۱ و در بازگشت از ۴۵ استفاده می‌شود. برای حفظ requestId پیشنهاد می‌شود ستون یکتای اجباری `loans.request_id` به `loan_requests.id` ارجاع دهد. دانشجو، نسخه و بازه باید با درخواست یکسان باشند.
- برای receivedBy پیشنهاد می‌شود `loans.received_by` به `employees.id` متصل شود. این ستون و return_date تا بازگشت تهی‌اند و با هم مقدار می‌گیرند. هیچ‌یک از دو ستون پیشنهادی در پیوست د نیست. برای داده‌های قبلی، شناسهٔ نامعلوم را نباید حدس زد.
- برای یک نسخه حداکثر یک امانت با تاریخ دریافت تهی مجاز است. تأیید یا بازگشت و افزایش شمارندهٔ مربوط به کارمند باید در یک تراکنش انجام شود (AC-29 و AC-30).
- نقش از نوع حساب مشخص می‌شود. توکن نشست و رمز خام ستون‌های این شش جدول نیستند. شیوهٔ نگهداری نشست در پیوست د تعیین نشده است.

## داده‌های محاسباتی و محرمانگی

| فیلد | روش محاسبه یا محدودیت |
|---|---|
| available | درست است اگر نسخه امانت جاری نداشته باشد. درخواست در انتظار اثری ندارد. مهمان این فیلد و شناسهٔ نسخه را نمی‌بیند. |
| status | Pending برای درخواست منتظر، OnLoan برای امانت جاری و Returned برای امانت پایان‌یافته |
| overdue | فقط برای امانت جاری، وقتی امروز از سررسید گذشته است. در گزارش دانشجو تعداد همین موارد است. |
| lateDays و lateReturns | روزهای تأخیر برابر اختلاف دریافت و سررسید با حداقل صفر است. فقط بازگشت‌های با تأخیر مثبت شمرده می‌شوند. |
| meanDays | میانگین فاصلهٔ دریافت از شروع برای امانت‌های پایان‌یافته، بدون نمونه صفر |
| topLate | حداکثر ده دانشجو با lateReturns مثبت، نزولی بر اساس تعداد و سپس صعودی بر اساس نام کاربری |
| totalLoans و activeLoans | کل امانت‌ها و زیرمجموعهٔ جاری آن‌ها برای دانشجو یا کل کتابخانه، بسته به گزارش |
| requests، students، books و count | شمار همهٔ درخواست‌ها، دانشجویان، نسخه‌ها و در StudentCount شمار دانشجویان. در StudentRanking فیلد students فهرست آمار همهٔ دانشجویان است. |
| history | امانت‌های جاری و پایان‌یافتهٔ دانشجوی هدف، فقط برای نقش مجاز |

## مرجع فیلدهای قرارداد API

هر سطر یک مدل است. همهٔ فیلدهای فهرست‌شده الزامی و غیرتهی هستند، مگر در BookChanges که دست‌کم یک فیلد لازم است. فیلد اضافه مجاز نیست. متن حداقل یک نویسه دارد. علامت [] فهرست را نشان می‌دهد. رمزها فقط ورودی‌اند. accessToken محرمانه است و tokenType روش استفاده از آن را نشان می‌دهد. error پیام فارسی خطاست.

| مدل | فیلد و نوع یا مقادیر مجاز |
|---|---|
| `Login` | `username: string`، `password: password`، `role: student / employee / manager` |
| `Session` | `accessToken: string`، `tokenType: Bearer`، `role: student / employee / manager`، `username: string` |
| `PasswordChange` | `oldPassword: password`، `newPassword: password` |
| `Registration` | `username: string`، `name: string`، `studentNumber: string`، `password: password` |
| `Student` | `username: string`، `name: string`، `studentNumber: string`، `active: boolean` |
| `Activation` | `active: boolean` |
| `NewEmployee` | `username: string`، `name: string`، `password: password` |
| `Employee` | `username: string`، `name: string`، `registered: integer ≥ 0`، `approved: integer ≥ 0`، `received: integer ≥ 0` |
| `PublicBook` | `title: string`، `author: string`، `year: integer ≥ 1`، `isbn: string` |
| `BookChanges` | `title: string`، `author: string`، `year: integer ≥ 1`، `isbn: string` |
| `Book` | `title: string`، `author: string`، `year: integer ≥ 1`، `isbn: string`، `id: integer ≥ 1`، `available: boolean` |
| `RequestInput` | `bookId: integer ≥ 1`، `start: date`، `end: date` |
| `PendingRequest` | `bookId: integer ≥ 1`، `start: date`، `end: date`، `id: integer ≥ 1`، `student: string`، `status: Pending` |
| `ActiveLoan` | `bookId: integer ≥ 1`، `start: date`، `end: date`، `id: integer ≥ 1`، `requestId: integer ≥ 1`، `student: string`، `title: string`، `approvedBy: string`، `status: OnLoan`، `overdue: boolean` |
| `ReturnedLoan` | `bookId: integer ≥ 1`، `start: date`، `end: date`، `id: integer ≥ 1`، `requestId: integer ≥ 1`، `student: string`، `title: string`، `approvedBy: string`، `status: Returned`، `returned: date`، `receivedBy: string`، `lateDays: integer ≥ 0` |
| `Loan` | ActiveLoan یا ReturnedLoan |
| `StudentCount` | `count: integer ≥ 0` |
| `GuestStats` | `students: integer ≥ 0`، `books: integer ≥ 0`، `totalLoans: integer ≥ 0`، `activeLoans: integer ≥ 0` |
| `StudentStats` | `username: string`، `totalLoans: integer ≥ 0`، `activeLoans: integer ≥ 0`، `overdue: integer ≥ 0`، `lateReturns: integer ≥ 0` |
| `Report` | `username: string`، `totalLoans: integer ≥ 0`، `activeLoans: integer ≥ 0`، `overdue: integer ≥ 0`، `lateReturns: integer ≥ 0`، `history: Loan[]` |
| `StudentRanking` | `students: StudentStats[]`، `topLate: StudentStats[] ≤ 10` |
| `LoanStats` | `requests: integer ≥ 0`، `totalLoans: integer ≥ 0`، `meanDays: number ≥ 0` |
| `Error` | `error: string` |
