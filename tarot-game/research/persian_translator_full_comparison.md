# Hasti Tarot — Complete Side-by-Side Persian (`فارسی`) Translator Comparison

> **Goal:** Compare all **4 local offline non-chatbot translators** side-by-side against the **English source** and a **natural, warm human-style Persian reference** on the exact same 3 Hasti Tarot readings — all tested on **quiet CPU (`0%` GPU fan spin)**.

## Quick Scorecard

| Model | Type & Size | Quiet CPU Speed | License | Tone & Register | Main Strengths / Flaws |
| :--- | :--- | :---: | :--- | :--- | :--- |
| **Reference Persian** *(Target Bar)* | Human-style Tarot prose | — | — | Warm, intimate, literary فارسی | Gold-standard benchmark for how **تاروت هستی** should sound aloud |
| **`google/TranslateGemma-4B`** | Dedicated Gemma-3 Translator (`2.37 GB` Q4) | `15.8s` *(~2s GPU)* | Gemma | **Warmest & most natural** | Recognizes Tarot context (*«کارت ...»*), idiomatic فارسی (*«شعله‌ای تازه از خلاقیت را روشن می‌کند»*); only needs our 78-Card Glossary + ZWNJ (`نیم‌فاصله`) pass |
| **`tencent/HY-MT1.5-1.8B`** | Dedicated WMT25 Translator (`1.08 GB` Q4) | `10.6–14.8s` | Open | Good formal فارسی | Decent flow, but leaves untranslated English card nouns (*«دو عدد Cups»*, *«سه عدد واند»*) and small typos (*«منتهد شده»*) |
| **`track9/IRIS-Translate-1.0`** | Pure EN↔FA NMT (`240.6 MB` INT8) | **`0.29–0.43s`** | Apache-2.0 | Consistent formal, literal | Blazing fast & tiny, but stiff *ترجمه‌زده* phrasing (*«فراوانی مواد»*) and dropped 1 verb in Sample 2 |
| **`facebook/nllb-200-distilled-600M`** | Pure Multilingual NMT (`617.4 MB` INT8) | `3.37–3.95s` | CC-BY-NC | Inconsistent (formal + slang) | Randomly mixes *«شما»* with *«حذر میکنه»، «سه تا عصا»، «انجام میده»* and mangled *The Hermit → «آرمیت»* |

---

## Sample 1 — Warm Love & Courage (*Two of Cups · Strength · The Sun*)

### English Source
> The Two of Cups appears in your past, reminding you of a deep mutual bond built on trust and open-hearted affection. Right now, Strength invites you to meet your emotions with quiet courage and gentle patience rather than force. Ahead, The Sun promises warmth, clarity, and joyful renewal — let your heart step into the light without fear.

### Reference Natural Persian *(Target Bar)*
> کارت **دو جام** در گذشتهٔ تو نشسته و یادآور پیوندی عمیق و دوطرفه است که بر پایهٔ اعتماد و دلی گشوده شکل گرفته. در حال حاضر، کارت **قدرت** تو را دعوت می‌کند که به جای زور و فشار، با شجاعتی آرام و صبری مهربان به استقبال احساساتت بروی. و پیشِ رویت، **خورشید** نوید گرما، روشنی و جانی تازه می‌دهد — بی‌هراس بگذار قلبت قدم در نور بگذارد.

### 1. `google/TranslateGemma-4B` (`15.8s` CPU · `2.37 GB`)
> کارت "دو فنجان" در گذشته شما ظاهر می‌شود و به شما یادآوری می‌کند که یک پیوند عمیق و متقابل بر پایه اعتماد و عشق صادقانه ایجاد کرده‌اید. در حال حاضر، کارت "قدرت" از شما می‌خواهد که با آرامش و صبر، احساسات خود را به جای زور، مدیریت کنید. در آینده، کارت "خورش" وعده می‌دهد که گرمای، وضوح و تجدید حیات را به شما هدیه خواهد داد - اجازه دهید قلب شما بدون ترس وارد نور شود.

### 2. `tencent/HY-MT1.5-1.8B` (`11.1s` CPU · `1.08 GB`)
> دو عدد “Cups” در گذشته شما ظاهر می‌شوند؛ این عددها به شما یادآوری می‌کنند که رابطه‌ای عمیق و مبتنی بر اعتماد و محبت وجود دارد. در حال حاضر، “Strength” از شما می‌خواهد که احساسات خود را با شجاعت آرام و صبر ملایم به نحوه‌ای بیان کنید، نه با استفاده از زور. در آینده، “Sun” به شما گرمی، وضوح و تازگی را هدیه می‌دهد؛ لطفاً قلب خود را بدون ترس در آن روشنایی قرار دهید.

### 3. `track9/IRIS-Translate-1.0` (`0.29s` CPU · `240.6 MB`)
> دو جام در گذشته شما ظاهر می‌شود و به شما یادآوری می‌کند که یک پیوند متقابل عمیق بر اساس اعتماد و محبت باز ساخته شده است. در حال حاضر، Strength از شما دعوت می‌کند تا احساسات خود را با شجاعت آرام و صبر ملایم به جای زور برآورده کنید. پیش رو، خورشید وعده گرما، وضوح و تجدید شادی را می‌دهد - اجازه دهید قلب شما بدون ترس وارد نور شود.

### 4. `facebook/nllb-200-distilled-600M` INT8 (`3.53s` CPU · `617.4 MB`)
> دو جام در گذشته شما ظاهر شده و به شما یادآوری می‌کند که یک پیوند متقابل عمیق بر اساس اعتماد و محبت با قلب باز ساخته شده است. در حال حاضر، قدرت شما را دعوت می‌کند تا با شجاعت آرام و صبر و شکیبایی به جای زور با احساسات خود مواجه شوید. در آینده، خورشید وعده گرمایی، روشنایی و تجدید شادمانی می‌دهد اجازه دهید قلب شما بدون ترس به نور قدم بزند.

---

## Sample 2 — Shadow & Reversed Reflection (*The Tower Reversed · Seven of Swords · The Hermit*)

### English Source
> With The Tower reversed, you have been quietly holding back a change you already know is necessary, hoping to avoid disruption. The Seven of Swords warns against hiding your true feelings from yourself or rushing into clever shortcuts. Pause and listen to The Hermit: a brief season of solitude and honest inner reflection will show you the wisest path forward.

### Reference Natural Persian *(Target Bar)*
> با **برجِ وارونه**، مدتی است در سکوت جلوی تغییری را گرفته‌ای که در دل خود می‌دانی ناگزیر است، فقط به امید آنکه از آشفتگی دور بمانی. **هفت شمشیر** هشدار می‌دهد که احساسات واقعی‌ات را از خودت پنهان نکنی و دنبال میان‌برهای زیرکانه نروی. لحظه‌ای مکث کن و به ندای **گوشه‌نشین** گوش بسپار: کمی خلوت و درنگِ صادقانه با خود، خردمندانه‌ترین راهِ پیشِ رو را به تو نشان خواهد داد.

### 1. `google/TranslateGemma-4B` (`15.78s` CPU · `2.37 GB`)
> با توجه به اینکه کارت "The Tower" وارونه شده است، شما به طور مخفیانه در حال جلوگیری از تغییری هستید که می دانید ضروری است، و امیدوارید که از هرگونه اختلال جلوگیری کنید. کارت "Seven of Swords" شما را به پنهان کردن احساسات واقعی خود یا استفاده از راه حل های سریع هشدار می دهد. مکث کنید و به نصیحت های "The Hermit" گوش دهید: یک دوره کوتاه تنهایی و تأمل صادقانه، راه درست را برای شما نشان خواهد داد.

### 2. `tencent/HY-MT1.5-1.8B` (`14.78s` CPU · `1.08 GB`)
> با برگرداندن «برج»، شما در واقع تلاش کرده‌اید تا تغییراتی را که ضروری هستند، به آرامی پنهان کنید؛ امیدوارید که از ایجاد اختلالات جلوگیری کنید. «هفت شمشیر» هشدار می‌دهد که نباید احساسات واقعی خود را از دید خود پنهان کرد یا برای رسیدن به نتایج بهتر، روش‌های سریع و مخفیانه استفاده کنید. لطفاً مکث کنید و به حرف‌های «راهب» گوش دهید؛ یک دوره کوتاه از تنهایی و تأملات درونی، راه حل بهتری برای شما خواهد بود.

### 3. `track9/IRIS-Translate-1.0` (`0.43s` CPU · `240.6 MB`)
> با وارونه شدن برج، شما بی سر و صدا تغییراتی را که از قبل می‌دانید ضروری است، به امید جلوگیری از اختلال. هفت شمشیر هشدار می‌دهند که احساسات واقعی خود را از خودتان پنهان نکنید یا به سمت میانبرهای هوشمندانه عجله نکنید. مکث کنید و به هرمیت گوش دهید: یک فصل کوتاه از تنهایی و تفکر صادقانه درونی، عاقلانه‌ترین مسیر رو به جلو را به شما نشان می‌دهد.

### 4. `facebook/nllb-200-distilled-600M` INT8 (`3.95s` CPU · `617.4 MB`)
> با برگشت برج، شما به طور ساکت تغییراتی را که قبلاً می‌دانید ضروری است به عقب نگه می‌دارید، به امید جلوگیری از اختلال. هفت شمشیر از پنهان کردن احساسات واقعی از خودت یا عجله کردن به راه کوتاه هوشمندانه حذر میکنه توقف کن و به "آرمیت" گوش بده: یک فصل کوتاه تنهایی و بازنگری درونی صادقانه به تو عاقلانه‌ترین راه را نشان خواهد داد.

---

## Sample 3 — Career & Sacred Fire (*King of Pentacles · Three of Wands · Ace of Wands*)

### English Source
> The King of Pentacles grounds your work in steady craftsmanship, patience, and material abundance. Together with the Three of Wands, your earlier efforts are finally reaching distant horizons and opening new doors. Now the Ace of Wands sparks a fresh wave of creative fire — trust your vision and take the bold first step.

### Reference Natural Persian *(Target Bar)*
> **شاه سکه** کار و مسیرت را بر پایهٔ مهارتِ استوار، شکیبایی و برکت و فراوانیِ مادی محکم می‌کند. در کنار **سه عصا**، تلاش‌های گذشته‌ات سرانجام به افق‌های دورتر می‌رسند و درهای تازه‌ای به رویت می‌گشایند. و اکنون **آس عصا** جرقه‌ای تازه از آتشِ آفرینش در جانت می‌زند — به بینشت اعتماد کن و نخستین گامِ جسورانه را بردار.

### 1. `google/TranslateGemma-4B` (`24.04s` CPU · `2.37 GB` — *note: raw run echoed the prompt instruction line once; easily stripped*)
> کارت "Pentacles" بر کار شما تأکید دارد و آن را با مهارت، صبر و ثروت مادی پیوند می‌دهد. در کنار کارت "Three of Wands"، تلاش‌های قبلی شما در نهایت به افق‌های دوردست می‌رسند و درها را برای شما باز می‌کنند. اکنون، کارت "Ace of Wands" شعله‌ای تازه از خلاقیت را روشن می‌کند - به دیدگاه خود اعتماد کنید و اولین قدم جسورانه را بردارید.

### 2. `tencent/HY-MT1.5-1.8B` (`10.61s` CPU · `1.08 GB`)
> پادشاه پنتاکل‌ها، کارهای شما را بر پایه مهارت‌های صحیح، صبر و منابع فراوان ایجاد می‌کند. همراه با سه عدد «واند»، تلاش‌های قبلی شما بالاخره به سمت اهداف دوردست منتهد شده و درها جدیدی برای شما باز می‌شوند. حالا، عدد «واند»، نشانه‌ای از روشن شدن تخیل خلاقانه شماست؛ ابتدا با اعتماد به نظری که دارید، قدم اول را بردارید.

### 3. `track9/IRIS-Translate-1.0` (`0.35s` CPU · `240.6 MB`)
> پادشاه پنتاکلس کار شما را در صنعت ثابت، صبر و فراوانی مواد پایه گذاری می‌کند. همراه با سه عصا، تلاش‌های قبلی شما در نهایت به افق‌های دور می‌رسد و درهای جدیدی را باز می‌کند. اکنون آس عصا موج جدیدی از آتش خلاقانه را ایجاد می‌کند - به دیدگاه خود اعتماد کنید و اولین قدم جسورانه را بردارید.

### 4. `facebook/nllb-200-distilled-600M` INT8 (`3.37s` CPU · `617.4 MB`)
> پادشاه پنتاکلس کار شما رو با مهارت ثابت، صبر و ثروت مادی انجام میده. با سه تا عصا، تلاش‌های قبلی شما بالاخره به افق‌های دور می‌رسد و درهای جدیدی را باز می‌کند. حالا اس عصا یک موج تازه از آتش خلاقانه را تحریک می‌کند اعتماد به چشم انداز خود را و گام اول جسورانه.
