# Persian (فارسی) Translator Taste Test — IRIS-Translate-1.0 vs NLLB-200-600M

- **Device:** Quiet CPU (4 threads, `0%` GPU, CTranslate2 INT8)
- **Model Load Times:** `IRIS-1.0`: `0.28s` (`~130 MB` en-fa) · `NLLB-600M INT8`: `0.76s` (`~600 MB`)

## Sample 1 — Warm Love & Courage (Two of Cups · Strength · The Sun)

**English Source:**  
The Two of Cups appears in your past, reminding you of a deep mutual bond built on trust and open-hearted affection. Right now, Strength invites you to meet your emotions with quiet courage and gentle patience rather than force. Ahead, The Sun promises warmth, clarity, and joyful renewal — let your heart step into the light without fear.

**1. IRIS-Translate-1.0 (`0.29s` CPU · Apache-2.0):**

> دو جام در گذشته شما ظاهر می‌شود و به شما یادآوری می‌کند که یک پیوند متقابل عمیق بر اساس اعتماد و محبت باز ساخته شده است. در حال حاضر، Strength از شما دعوت می‌کند تا احساسات خود را با شجاعت آرام و صبر ملایم به جای زور برآورده کنید. پیش رو، خورشید وعده گرما، وضوح و تجدید شادی را می‌دهد - اجازه دهید قلب شما بدون ترس وارد نور شود.

**2. NLLB-200-distilled-600M INT8 (`3.53s` CPU · CC-BY-NC):**

> دو جام در گذشته شما ظاهر شده و به شما یادآوری می‌کند که یک پیوند متقابل عمیق بر اساس اعتماد و محبت با قلب باز ساخته شده است. در حال حاضر، قدرت شما را دعوت می‌کند تا با شجاعت آرام و صبر و شکیبایی به جای زور با احساسات خود مواجه شوید. در آینده، خورشید وعده گرمایی، روشنایی و تجدید شادمانی می‌دهد اجازه دهید قلب شما بدون ترس به نور قدم بزند.

## Sample 2 — Shadow & Reversed Reflection (The Tower Reversed · Seven of Swords · The Hermit)

**English Source:**  
With The Tower reversed, you have been quietly holding back a change you already know is necessary, hoping to avoid disruption. The Seven of Swords warns against hiding your true feelings from yourself or rushing into clever shortcuts. Pause and listen to The Hermit: a brief season of solitude and honest inner reflection will show you the wisest path forward.

**1. IRIS-Translate-1.0 (`0.43s` CPU · Apache-2.0):**

> با وارونه شدن برج، شما بی سر و صدا تغییراتی را که از قبل می‌دانید ضروری است، به امید جلوگیری از اختلال. هفت شمشیر هشدار می‌دهند که احساسات واقعی خود را از خودتان پنهان نکنید یا به سمت میانبرهای هوشمندانه عجله نکنید. مکث کنید و به هرمیت گوش دهید: یک فصل کوتاه از تنهایی و تفکر صادقانه درونی، عاقلانه‌ترین مسیر رو به جلو را به شما نشان می‌دهد.

**2. NLLB-200-distilled-600M INT8 (`3.95s` CPU · CC-BY-NC):**

> با برگشت برج، شما به طور ساکت تغییراتی را که قبلاً می‌دانید ضروری است به عقب نگه می‌دارید، به امید جلوگیری از اختلال. هفت شمشیر از پنهان کردن احساسات واقعی از خودت یا عجله کردن به راه کوتاه هوشمندانه حذر میکنه توقف کن و به "آرمیت" گوش بده: یک فصل کوتاه تنهایی و بازنگری درونی صادقانه به تو عاقلانه‌ترین راه را نشان خواهد داد.

## Sample 3 — Career & Sacred Fire (King of Pentacles · Three of Wands · Ace of Wands)

**English Source:**  
The King of Pentacles grounds your work in steady craftsmanship, patience, and material abundance. Together with the Three of Wands, your earlier efforts are finally reaching distant horizons and opening new doors. Now the Ace of Wands sparks a fresh wave of creative fire — trust your vision and take the bold first step.

**1. IRIS-Translate-1.0 (`0.35s` CPU · Apache-2.0):**

> پادشاه پنتاکلس کار شما را در صنعت ثابت، صبر و فراوانی مواد پایه گذاری می‌کند. همراه با سه عصا، تلاش‌های قبلی شما در نهایت به افق‌های دور می‌رسد و درهای جدیدی را باز می‌کند. اکنون آس عصا موج جدیدی از آتش خلاقانه را ایجاد می‌کند - به دیدگاه خود اعتماد کنید و اولین قدم جسورانه را بردارید.

**2. NLLB-200-distilled-600M INT8 (`3.37s` CPU · CC-BY-NC):**

> پادشاه پنتاکلس کار شما رو با مهارت ثابت، صبر و ثروت مادی انجام میده. با سه تا عصا، تلاش‌های قبلی شما بالاخره به افق‌های دور می‌رسد و درهای جدیدی را باز می‌کند. حالا اس عصا یک موج تازه از آتش خلاقانه را تحریک می‌کند اعتماد به چشم انداز خود را و گام اول جسورانه.
