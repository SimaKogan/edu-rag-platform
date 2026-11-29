export type Lang = "en" | "he" | "ru";
// `doc` is the language name sent to the backend, so generated documents follow the UI language by default.
export const LANGS: { code: Lang; label: string; dir: "ltr" | "rtl"; doc: string }[] = [
  { code: "en", label: "English", dir: "ltr", doc: "English" },
  { code: "he", label: "עברית", dir: "rtl", doc: "Hebrew" },
  { code: "ru", label: "Русский", dir: "ltr", doc: "Russian" },
];

const en = {
  sub: "AI assistant for teachers. Only a pseudonym of the student ever reaches the LLM and the audit log.",
  search: "Search by ID or name…", s1: "1. Student", id: "ID number", grade: "Grade", first: "First name", last: "Last name",
  track: "Track", regular: "Mainstream education", special: "Special education", diagnosis: "Diagnosis / special needs",
  strengths: "Strengths", difficulties: "Difficulties", goals: "Goals", save: "Save student", saved: "Student saved.",
  s2: "2. Knowledge base", source: "Source name", kbText: "Text (guidelines, accommodations, templates)",
  addKb: "Add to knowledge base", upload: "…or upload a file (PDF, DOCX, TXT, MD)",
  ingested: (n: number) => `Ingested ${n} chunk(s).`, ingestedFile: (n: number, f: string) => `Ingested ${n} chunk(s) from ${f}.`,
  s3: "3. Generate document", doc: "Document", iep: "Individual education plan", curriculum: "Curriculum", report: "Progress report",
  language: "Language", extra: "Extra instructions (optional)", generate: "Generate", working: "Working…",
  grounded: "grounded", notGrounded: "NOT grounded", student: "student", sources: "Sources", none: "none",
  dash: "Quality dashboard (live from Kafka audit)", docs: "documents generated", rate: "grounded rate", ungrounded: "ungrounded",
  below: "Grounded rate is below the 95% target.", received: "Received", pseudo: "Student (pseudonym)", kind: "Kind",
  groundedCol: "Grounded", yes: "yes", no: "no", auditDown: "Audit service unavailable", error: "Error",
};
export type Dict = typeof en;

const he: Dict = {
  sub: "עוזר בינה מלאכותית למורים. רק כינוי של התלמיד מגיע למודל וליומן הביקורת.",
  search: "חיפוש לפי תעודת זהות או שם…", s1: "1. תלמיד", id: "תעודת זהות", grade: "כיתה", first: "שם פרטי", last: "שם משפחה",
  track: "מסלול", regular: "חינוך רגיל", special: "חינוך מיוחד", diagnosis: "אבחון / צרכים מיוחדים",
  strengths: "חוזקות", difficulties: "קשיים", goals: "מטרות", save: "שמירת תלמיד", saved: "התלמיד נשמר.",
  s2: "2. בסיס ידע", source: "שם המקור", kbText: "טקסט (הנחיות, התאמות, תבניות)",
  addKb: "הוספה לבסיס הידע", upload: "…או העלאת קובץ (PDF, DOCX, TXT, MD)",
  ingested: (n) => `נקלטו ${n} קטעים.`, ingestedFile: (n, f) => `נקלטו ${n} קטעים מהקובץ ${f}.`,
  s3: "3. יצירת מסמך", doc: "מסמך", iep: "תוכנית חינוכית אישית", curriculum: "תוכנית לימודים", report: "דוח התקדמות",
  language: "שפה", extra: "הנחיות נוספות (אופציונלי)", generate: "יצירה", working: "מעבד…",
  grounded: "מבוסס על מקורות", notGrounded: "לא מבוסס על מקורות", student: "תלמיד", sources: "מקורות", none: "אין",
  dash: "לוח איכות (ביקורת חיה מ-Kafka)", docs: "מסמכים שנוצרו", rate: "שיעור ביסוס", ungrounded: "ללא ביסוס",
  below: "שיעור הביסוס נמוך מהיעד של 95%.", received: "התקבל", pseudo: "תלמיד (כינוי)", kind: "סוג",
  groundedCol: "מבוסס", yes: "כן", no: "לא", auditDown: "שירות הביקורת אינו זמין", error: "שגיאה",
};

const ru: Dict = {
  sub: "ИИ-помощник для учителей. В модель и журнал аудита попадает только псевдоним ученика.",
  search: "Поиск по номеру или имени…", s1: "1. Ученик", id: "Номер (ת״ז)", grade: "Класс", first: "Имя", last: "Фамилия",
  track: "Трек", regular: "Обычное образование", special: "Специальное образование", diagnosis: "Заключение / особые потребности",
  strengths: "Сильные стороны", difficulties: "Трудности", goals: "Цели", save: "Сохранить ученика", saved: "Ученик сохранён.",
  s2: "2. База знаний", source: "Название источника", kbText: "Текст (методики, адаптации, шаблоны)",
  addKb: "Добавить в базу знаний", upload: "…или загрузите файл (PDF, DOCX, TXT, MD)",
  ingested: (n) => `Добавлено фрагментов: ${n}.`, ingestedFile: (n, f) => `Из файла ${f} добавлено фрагментов: ${n}.`,
  s3: "3. Создать документ", doc: "Документ", iep: "Индивидуальная программа", curriculum: "Программа обучения", report: "Отчёт о прогрессе",
  language: "Язык", extra: "Дополнительные указания (необязательно)", generate: "Создать", working: "Работаю…",
  grounded: "подтверждено источниками", notGrounded: "НЕ подтверждено источниками", student: "ученик", sources: "Источники", none: "нет",
  dash: "Панель качества (живые данные из Kafka)", docs: "документов создано", rate: "доля подтверждённых", ungrounded: "без подтверждения",
  below: "Доля подтверждённых ответов ниже цели 95%.", received: "Получено", pseudo: "Ученик (псевдоним)", kind: "Тип",
  groundedCol: "Подтверждён", yes: "да", no: "нет", auditDown: "Сервис аудита недоступен", error: "Ошибка",
};

export const dict: Record<Lang, Dict> = { en, he, ru };
