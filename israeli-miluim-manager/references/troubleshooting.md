# Troubleshooting

### Error: "Employer refuses to advance salary during miluim"
Cause: Employer may be unaware of legal obligation, facing cash flow issues, or acting in bad faith.
Solution:
1. Cite the Reserve Duty Compensation Law requiring salary advancement
2. Remind employer that Bituach Leumi reimburses the full amount, plus 20% for social contributions (if private sector)
3. **Fallback:** file **Form 502**, the reservist's own claim, and be paid directly. Form 510 is the employer's wage confirmation and only they can file it. Independent of any complaint against the employer.
4. File complaint with the Labor Court (Beit Din LaAvoda). Filing fee is 1% of claim, minimum NIS 168 (many common labor claims are exempt from fees)

### Error: "Bituach Leumi rejected compensation claim"
Cause: Missing or incorrect Form 3010, or income documentation gaps. Note that BL arrears are NOT a cause: BTL does not offset a debt against reserve pay unless the recipient asks it to, or filing deadline exceeded.
Solution:
1. Verify Form 3010 dates match actual service period
2. Ensure income documentation covers the 3 months before service (or longer if Amendment 253 fixed-base applies)
3. Do NOT chase BL arrears as an explanation. Offset happens only on the recipient's own request, so a debt is not why the payment is missing
4. If the claim was rejected, the operative remedy is a filing with the **regional Labour Court within 12 months of the day the decision was delivered** (reg. 1(b), תקנות הביטוח הלאומי (מועדים להגשת תובענות)). A request to **ועדת תביעות** to re-examine may be made within 6 months, but that committee can only RECOMMEND reconsideration and does **not** pause the 12-month clock. Free Ministry of Justice legal aid is available with no means test. That track covers Labour Court proceedings **where the Institute is a party**, and expressly excludes a claim for insurance contributions or a claim **against an employer**, so a reservist suing their EMPLOYER over withheld reserve pay falls outside it and back onto the ordinary income test.
5. Contact Bituach Leumi service center at *6050 for the specific rejection reason

### Error: "Tax Authority rejected Amendment 283 combat credit"
Cause: Submitted ishur sherut miluim (service confirmation) instead of ishur lochem (combat confirmation), or unit commander has not classified the days as combat.
Solution:
1. Download ishur lochem from miluim.idf.il (different document from ishur sherut)
2. If unit has not classified the days as combat, contact unit commander or Reserve Branch to challenge
3. Resubmit with both documents attached to Form 101 or annual filing

### Error: "Employer terminated reservist within protection period"
Cause: dismissal inside a protected window. 30 days comes from Section 41A(b) and is waived only by ועדת התעסוקה (Ministry of Defence); days 31-60, for 60+ days served in the calendar year including 7 consecutive, come from a collective-agreement extension order and are waived only by ועדת פיקוח (Ministry of Labour). Route the case to the right committee.
Solution: the dismissal is void by law. File with the Labor Court; see `references/2026-law-changes.md` for the tiered protection and the spouse extension.

### Error: "I served combat miluim but received no Tagmul Nosaf"
Cause: Tagmul Nosaf and Tagmul Meyuchad are IDF payments, so people chase them at Bituach Leumi and are told there is no record.
Solution: chase them at the IDF hotline **1111 ext. 4**, never *6050, and confirm the bank account registered with the unit is current. Note the 2026 tagmul nosaf terms are not restated in the 2026 IDF policy, so the threshold is 10+ cumulative shamap days in a calendar year (s.19).

### Error: "Keren HaSiyua online form fails with `Error Saving ... (518)` or `Process Not Found (550)`"
Cause: Heavy portal load on the Wiz/Mushlam file-save handler (`formgenfiles.aspx`). `518` is typically a transient server-side save failure (not a bad filename or corrupt PDF — it happens even on clean unsigned ASCII JPGs). `550` means the server-side transaction/session expired.
Solution:
1. **On `518`:** do **not** close or refill the form — leave the tab open and click `Retry`, verify files and signature remain intact, and resubmit every few minutes until it clears. (If a submission shows success with no ticket number or SMS during peak load, do not blindly duplicate it — the portal queues ingestion.)
2. **On `550`:** the transaction is dead — open a fresh form from `miluim.idf.il` (`אזור אישי` -> `קרן הסיוע`).
3. **Form limits:** online forms allow up to **6 receipt files** per claim (merge multi-receipt vendors into one chronological PDF or split into separate non-duplicate claims noting part 1/2) and **300 characters** in free text. Omit military unit/rank/location details and ID-card scans.
4. **Hard-deadline email fallback:** email full details and error screenshots to `Keren.Siyua@digital.idf.il`. **Never attach `.zip` archives** — the `digital.idf.il` mail gateway rejects them with `Undeliverable: *** filetype ***`. Send plain `.pdf`/`.jpg`/`.png` attachments (short ASCII filenames) and verify you receive an `<ID:...>` confirmation auto-reply (keep the ticket ID for follow-up via **1111 ext. 4**, since the auto-reply notes unsolicited emails may close automatically).

---

# תרחישי תקלות ודוגמאות נוספות (עברית)

המקבילה העברית לתרחישים שלמעלה, בתוספת דוגמאות עבודה שהועברו לכאן מ-SKILL_HE.md.

### שגיאה: "המעסיק מסרב להקדים שכר במהלך מילואים"
סיבה: המעסיק לא מודע לחובה החוקית, מתמודד עם תזרים, או פועל בחוסר תום לב.
פתרון:
1. לציטט את חוק תגמולי מילואים שמחייב הקדמת שכר
2. להזכיר למעסיק שביטוח לאומי מחזיר את מלוא הסכום, בתוספת 20% עבור הפרשות סוציאליות (מעסיק פרטי)
3. **תחליף:** הגשת **טופס 502** (תביעה אישית לתגמולי מילואים) ישירות לביטוח לאומי, וקבלת התשלום ישירות. טופס 510 הוא אישור המעסיק ורק הוא יכול למלא אותו. זה לא מחליף תלונה לבית הדין לעבודה אלא מתווסף אליה.
4. הגשת תלונה לבית הדין לעבודה. אגרת הגשה: 1% מהתביעה, מינימום 168 ש"ח (תביעות שכר רגילות פטורות מאגרה)

### שגיאה: "ביטוח לאומי דחה תביעת תגמולים"
סיבה: טופס 3010 חסר או שגוי, או פערים בתיעוד הכנסות. שימו לב שחוב לביטוח לאומי אינו סיבה: התשלום מקוזז רק אם מקבל התשלום ביקש זאת. או חריגה ממועד ההגשה.
פתרון:
1. אימות שתאריכי טופס 3010 תואמים את תקופת השירות בפועל
2. וידוא שתיעוד ההכנסות מכסה את 3 החודשים שלפני השירות (או יותר, אם תיקון 253 חל)
3. אל תחפשו חוב לביטוח לאומי כהסבר. הקיזוז נעשה רק לבקשת מקבל התשלום, ולכן חוב אינו הסיבה לכך שהכסף לא הגיע.
4. אם התביעה נדחתה, הסעד המעשי הוא הגשת תובענה ל**בית הדין האזורי לעבודה תוך 12 חודשים** מיום שנמסרה ההחלטה (תקנה 1(ב) לתקנות הביטוח הלאומי (מועדים להגשת תובענות)). אפשר לבקש מ**ועדת תביעות** לבחון מחדש תוך 6 חודשים, אבל היא רק ממליצה ואינה עוצרת את מרוץ 12 החודשים. יש סיוע משפטי חינם ממשרד המשפטים, ללא מבחן הכנסה. המסלול הזה חל על הליכים בבית הדין לעבודה **שביטוח לאומי צד בהם**, ומוציא במפורש תביעה לתשלום דמי ביטוח או תביעה **נגד מעביד**. משרת מילואים שתובע את **המעסיק** על תגמולים שלא שולמו נמצא מחוץ למסלול הזה וחוזר למבחן ההכנסה הרגיל.
5. פנייה למרכז השירות של ביטוח לאומי (*6050) לסיבת הדחייה הספציפית

### שגיאה: "רשות המסים דחתה זיכוי לוחם לפי תיקון 283"
סיבה: הוגש אישור שירות מילואים במקום אישור לוחם, או שמפקדת היחידה לא סיווגה את הימים כלוחם.
פתרון:
1. הורדת אישור לוחם מ-miluim.idf.il (מסמך נפרד מאישור שירות)
2. אם היחידה לא סיווגה את הימים כלוחם, פנייה למפקדה או לאגף המילואים לערר
3. הגשה מחדש עם שני המסמכים מצורפים לטופס 101 או לדוח השנתי

### שגיאה: "המעסיק פיטר משרת מילואים בתוך תקופת ההגנה"
סיבה: המעסיק הפר את הגנת איסור הפיטורים אחרי שירות (חוסר ידיעה או בכוונה).
פתרון:
1. תיעוד תאריך הפיטורים ותאריך החזרה מהשירות
2. קביעת תקופת ההגנה **והוועדה הנכונה**, וזה החלק שהכי קל לטעות בו:
   - **30 הימים הראשונים** אחרי השירות מעוגנים בסעיף 41א(ב), וההיתר היחיד הוא של **ועדת התעסוקה** במשרד הביטחון. בתקופה הזאת אסור גם לקצץ את היקף המשרה או את ההכנסה, והימים האלה אינם נספרים במניין ההודעה המוקדמת.
   - **הימים 31 עד 60**, למי ששירת 60 ימים ומעלה בשנה קלנדרית מתוכם 7 רצופים לפחות, מקורם ב**צו הרחבה** הסכמי ולא בחוק, וההיתר הוא של **ועדת פיקוח** במשרד העבודה, שמחליטה תוך 14 יום.
   - פנייה לוועדה הלא נכונה מבזבזת את החלון שבו אפשר לפעול.
3. בדיקה אם מדובר בפיטורים **בגלל** השירות. אם כן, סעיף 41א(א1) קובע שהפיטורים בטלים, בלי קשר לתקופה בימים.
4. **בקשת ייצוג משפטי במימון משרד הביטחון.** אל תניחו שהאפשרות היחידה היא לשלם לעורך דין מהכיס. ההסדר חל על שכירים, דורש יותר משלושה ימי מילואים רצופים וקשר סיבתי, וכולל התחייבות להחזר אם יתברר שהפגיעה לא נבעה מהשירות.
5. שליחת מכתב רשמי שמצטט את תקופת ההגנה והמקור שלה
6. הגשת תלונה לבית הדין לעבודה עם תביעה להחזרה לעבודה ולפיצויים. סעיף 21 קובע פיצוי של פי 5 משכר חודשי, או פי 5 מהשכר הממוצע בפיטורים בניגוד ל-41א, לפי הגבוה, וזו רצפה שהוועדה רשאית לחרוג ממנה ולא תקרה
7. אגרת הגשה: 1% מסכום התביעה, מינימום 168 ש"ח (תביעות שכר רגילות פטורות מאגרה)

### שגיאה: "שירתתי במילואים אבל לא קיבלתי תגמול נוסף"
סיבה: התגמול הנוסף משולם על ידי **צה"ל** (לא ביטוח לאומי) עד 1 במאי של השנה שאחרי השנה המזכה, לא בסוף השירות. הרבה משרתים מחפשים אותו בביטוח לאומי ונאמר להם שאין רישום.
פתרון:
1. שימו לב שמדיניות צה"ל ל-2026 לא חוזרת על תנאי התגמול הנוסף, ולכן הסף הוא 10 ימי שמ"פ מצטברים ומעלה בשנה קלנדרית (סעיף 19)
2. המתנה עד 1 במאי בשנה שאחרי, ובדיקה שחשבון הבנק הרשום ביחידה מעודכן
3. אם לא התקבל, פנייה למוקד המילואים של צה"ל ב-**1111 שלוחה 4**. אל תתקשרו ל-*6050, זה ביטוח לאומי ואין שם רישום של התשלום הזה

### שגיאה: "טופס קרן הסיוע נכשל בשגיאת `Error Saving ... (518)` או `Process Not Found (550)`"
סיבה: עומס על שרת שמירת הקבצים (`formgenfiles.aspx`) בטפסי Wiz/מושל"ם. שגיאה `518` היא לרוב תקלת שמירה זמנית בצד השרת (לא בהכרח קובץ פגום — קורה גם ב-JPG נקי בשם אנגלי). שגיאה `550` מעידה שפג תוקף הטרנזקציה בשרת.
פתרון:
1. **בשגיאת `518`:** אל תסגרו ואל תמלאו את הטופס מחדש — השאירו את הלשונית פתוחה, לחצו `Retry`, ודאו שהקבצים והחתימה נשמרו, ונסו לשלוח שוב מדי כמה דקות עד שיעבור. (אם הופיע אישור בלי מספר פנייה/SMS בעומס שיא, אין צורך לשלוח כפול — הקליטה מתעכבת.)
2. **בשגיאת `550`:** הטרנזקציה מתה — פתחו טופס חדש דרך `miluim.idf.il` (`אזור אישי` -> `קרן הסיוע`).
3. **מגבלות הטופס:** עד **6 קבצי קבלות** להגשה (אפשר לאחד ספק יחיד ל-PDF כרונולוגי או לפצל לפניות נפרדות תוך ציון "חלק 1/2") ועד **300 תווים** בטקסט החופשי. אין לציין יחידה/דרגה/תפקיד/מיקום לחימה ואין לצרף צילום ת"ז. טופס 3010 לרוב אינו נדרש בפורטל (נמשך אוטומטית לפי ת"ז).
4. **גיבוי במייל לפני דד-ליין קשיח:** שלחו פירוט מלא ותצלום תקלה ל-`Keren.Siyua@digital.idf.il`. **לעולם אל תצרפו קבצי `.zip`** — שער האבטחה של `digital.idf.il` חוסם אותם (`Undeliverable: *** filetype ***`). צרפו קבצי `.pdf`/`.jpg`/`.png` רגילים בשמות אנגליים קצרים וודאו קבלת מענה אוטומטי עם `<ID:...>` לצורך המשך טיפול במוקד **1111 שלוחה 4**.


### דוגמה 3: מעסיק שואל על חובותיו
המשתמש אומר: "אחד העובדים שלי נקרא למילואים. מה אני צריך לעשות?"
פעולות:
1. הסבר חובת הקדמת שכר במהלך השירות (השכר הקובע = שכר טרום-שירות)
2. פירוט דרישות המשכיות פנסיה וקרן השתלמות
3. ציון שהמדינה מחזירה 20% מהשכר עבור הפרשות סוציאליות (מעסיקים פרטיים בלבד. קבוע מ-2026, עוגן בתיקון לחוק הביטוח הלאומי שפורסם ב-29.04.2026)
4. הסבר איסור פיטורים: 30 יום אחרי השירות לפי סעיף 41א(ב), בהיתר ועדת התעסוקה; והימים 31 עד 60, למי ששירת 60 ימים ומעלה בשנה מתוכם 7 רצופים, מכוח צו הרחבה ובהיתר ועדת פיקוח במשרד העבודה
5. ציון הגנות לבן/בת הזוג: שעת היעדרות בתשלום ליום במהלך שירות של 5+ ימים, עד 8 ימי חופשה לבן/בת זוג עם ילד עד גיל 14
6. הדרכה לתהליך החזר דרך פורטל המעסיקים של ביטוח לאומי
7. אם המעסיק במגזר הציבורי, ציון שהחזר ה-20% לא חל
תוצאה: המעסיק עומד בכל החובות החוקיות ותובע החזר כנדרש.

### דוגמה 4: לוחם בודק הטבות מס 2026
המשתמש אומר: "שירתתי 120 ימי לחימה השנה. אילו הטבות מס מגיעות לי?"
פעולות:
1. זיהוי דרגת זיכוי גבוהה ביותר: 110+ ימי לחימה = 4.0 נקודות זיכוי = 11,616 ש"ח, שיינתנו בשנת המס שאחרי שנת השירות
2. אישור שצריך שני אישורים: אישור שירות + אישור לוחם
3. בדיקת רמת הכנסה לזכאות להשלמה לרצפת פיצוי מינימלית (מתחת ל-9,863 ש"ח לחודש) ולתקרה (מעל 51,910 ש"ח לחודש)
4. אישור זכאות לתגמול מיוחד בשתי השכבות: 133.33 ש"ח ליום על הימים 32 עד 60, ומעבר ליום ה-60 תעריף שנקבע לפי שנת השירות
5. אישור זכאות למענקי אכ"א (מענק משפחה מוגדל אם 40+ ימים עם ילד עד גיל 14)
6. הגשת טופס 101 למעסיק או הגשה ישירה לרשות המסים
7. אם עצמאי, בדיקת חלון הגשה למענק נזק עקיף
תוצאה: המשרת תובע זיכויי מס מקסימליים, החזר שכר, תגמול מיוחד ומענקי אכ"א רלוונטיים.

### דוגמה 5: לוחם עם פוסט-טראומה משירות
המשתמש אומר: "אני סובל מפלאשבקים והתקפי חרדה מאז המבצע. מה לעשות?"
פעולות:
1. המלצה ליצור קשר מיידי עם מוקד אכ"א 8944 (24/7, אבחון וטיפול חינם, ללא צורך בקביעת נכות)
2. הסבר שפגיעות מילואים (גופניות ונפשיות) מטופלות במשרד הביטחון (אגף השיקום), לא בביטוח לאומי
3. טיפול נפשי חינם זמין דרך קרן הסיוע גם לפני תביעת נכות רשמית
4. אם רוצים הכרה רשמית: לתעד את הטראומה, להגיש דרך shikum.mod.gov.il, קצין התגמולים בודק וועדה רפואית קובעת את אחוזי הנכות
5. אחוזי הנכות שתקבע הוועדה הם שקובעים את הזכאות לתגמולים ולהטבות. בפגיעה שלא בעת מילוי תפקיד נדרשים לפחות 20% נכות כדי לקבל זכויות מאגף השיקום
6. בני משפחה גם יכולים לגשת לתקציב טיפול דרך קרן הסיוע
תוצאה: המשתמש מקבל טיפול מיידי ומבין את נתיב ההכרה הארוך-טווח.

