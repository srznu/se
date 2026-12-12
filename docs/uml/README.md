# طراحی کتابخانه دانشگاه | نسخه ۱.۰
[سند مبنا](../../SRS_README.md) · طراحی هدف با لحاظ شکاف‌های پیوست ب. نام متدها، DTOها و مسیر ورود پیشنهادی‌اند. مسیرهای سرویس زیر /api قرار دارند. در تمام عملیات خصوصی نقش و تطابق هویت با مسیر بررسی شود. تغییرات زیر قفل تا پایان ذخیره انجام شوند و در خطا وضعیت قبلی حفظ شود.
برای بازتولید از ریشه مخزن با PlantUML 1.2025.4 و Graphviz دستور `plantuml -tsvg docs/uml/*/*.puml` را اجرا کنید.

## 01-use-case

نمودار | مبنا | فایل
---|---|---
[UC-01 · Overview](01-use-case/UC-01.svg) | 4 / 7.2 | [PlantUML](01-use-case/UC-01.puml)
[UC-02 · Student](01-use-case/UC-02.svg) | 6.2.2 | [PlantUML](01-use-case/UC-02.puml)
[UC-03 · Guest](01-use-case/UC-03.svg) | 6.2.3 | [PlantUML](01-use-case/UC-03.puml)
[UC-04 · Employee](01-use-case/UC-04.svg) | 6.2.4 | [PlantUML](01-use-case/UC-04.puml)
[UC-05 · Manager](01-use-case/UC-05.svg) | 6.2.5 | [PlantUML](01-use-case/UC-05.puml)

## 02-class

نمودار | مبنا | فایل
---|---|---
[CD-01 · Domain](02-class/CD-01.svg) | 7.3 | [PlantUML](02-class/CD-01.puml)
[CD-02 · Accounts](02-class/CD-02.svg) | BR-1,7,8,11 | [PlantUML](02-class/CD-02.puml)
[CD-03 · Circulation](02-class/CD-03.svg) | BR-2..6 | [PlantUML](02-class/CD-03.puml)
[CD-04 · Services](02-class/CD-04.svg) | 5.2 / 6.2 | [PlantUML](02-class/CD-04.puml)
[CD-05 · Storage](02-class/CD-05.svg) | 5.2 / 6.4.3 | [PlantUML](02-class/CD-05.puml)
[CD-06 · Reports](02-class/CD-06.svg) | BR-6,9..11 | [PlantUML](02-class/CD-06.puml)
[CD-07 · REST projections](02-class/CD-07.svg) | 6.4.1 / G3 | [PlantUML](02-class/CD-07.puml)

## 03-sequence

نمودار | مبنا | فایل
---|---|---
[SD-01 · Registration](03-sequence/SD-01.svg) | FR-1.1 | [PlantUML](03-sequence/SD-01.puml)
[SD-02 · Login](03-sequence/SD-02.svg) | G1 | [PlantUML](03-sequence/SD-02.puml)
[SD-03 · Search](03-sequence/SD-03.svg) | FR-1.3 | [PlantUML](03-sequence/SD-03.puml)
[SD-04 · Request](03-sequence/SD-04.svg) | FR-1.4 | [PlantUML](03-sequence/SD-04.puml)
[SD-05 · Approval](03-sequence/SD-05.svg) | FR-3.5 | [PlantUML](03-sequence/SD-05.puml)
[SD-06 · Return](03-sequence/SD-06.svg) | FR-3.8 | [PlantUML](03-sequence/SD-06.puml)
[SD-07 · Register book](03-sequence/SD-07.svg) | FR-3.3 | [PlantUML](03-sequence/SD-07.puml)
[SD-08 · Edit book](03-sequence/SD-08.svg) | FR-3.4 | [PlantUML](03-sequence/SD-08.puml)
[SD-09 · Student status](03-sequence/SD-09.svg) | FR-3.7 | [PlantUML](03-sequence/SD-09.puml)
[SD-10 · Create employee](03-sequence/SD-10.svg) | FR-4.1 | [PlantUML](03-sequence/SD-10.puml)
[SD-11 · Performance](03-sequence/SD-11.svg) | FR-4.2 | [PlantUML](03-sequence/SD-11.puml)
[SD-12 · Loan reports](03-sequence/SD-12.svg) | FR-4.3 / FR-4.4 | [PlantUML](03-sequence/SD-12.puml)
[SD-13 · Persistence](03-sequence/SD-13.svg) | 5.4 / G9 / G14 | [PlantUML](03-sequence/SD-13.puml)

## 04-activity

نمودار | مبنا | فایل
---|---|---
[AD-01 · Registration](04-activity/AD-01.svg) | FR-1.1 | [PlantUML](04-activity/AD-01.puml)
[AD-02 · Login](04-activity/AD-02.svg) | G1 | [PlantUML](04-activity/AD-02.puml)
[AD-03 · Search](04-activity/AD-03.svg) | FR-1.3 / FR-2.2 | [PlantUML](04-activity/AD-03.puml)
[AD-04 · Request](04-activity/AD-04.svg) | FR-1.4 | [PlantUML](04-activity/AD-04.puml)
[AD-05 · Approval](04-activity/AD-05.svg) | FR-3.5 | [PlantUML](04-activity/AD-05.puml)
[AD-06 · Return](04-activity/AD-06.svg) | FR-3.8 | [PlantUML](04-activity/AD-06.puml)
[AD-07 · Catalog](04-activity/AD-07.svg) | FR-3.3 / FR-3.4 | [PlantUML](04-activity/AD-07.puml)
[AD-08 · Reports](04-activity/AD-08.svg) | BR-6,9,10 | [PlantUML](04-activity/AD-08.puml)

## 05-state-machine

نمودار | مبنا | فایل
---|---|---
[SM-01 · Student](05-state-machine/SM-01.svg) | BR-1 | [PlantUML](05-state-machine/SM-01.puml)
[SM-02 · Copy](05-state-machine/SM-02.svg) | BR-3 | [PlantUML](05-state-machine/SM-02.puml)
[SM-03 · Loan lifecycle](05-state-machine/SM-03.svg) | 7.4 / BR-2..6 | [PlantUML](05-state-machine/SM-03.puml)

## 06-component

نمودار | مبنا | فایل
---|---|---
[CO-01 · Components](06-component/CO-01.svg) | 5.2 | [PlantUML](06-component/CO-01.puml)

## 07-package

نمودار | مبنا | فایل
---|---|---
[PK-01 · Packages](07-package/PK-01.svg) | 5.2 | [PlantUML](07-package/PK-01.puml)

## 08-deployment

نمودار | مبنا | فایل
---|---|---
[DP-01 · Deployment](08-deployment/DP-01.svg) | 5.4 | [PlantUML](08-deployment/DP-01.puml)
