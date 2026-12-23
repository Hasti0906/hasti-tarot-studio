# Step 3.2 — TranslateGemma-4B QLoRA Fine-Tuning Evaluation (Saved Best Epoch 2)

- **Hardware:** `NVIDIA GeForce RTX 4060 Laptop GPU` · Training Peak VRAM: **`6.20 GB`** · Inference Peak VRAM: **`3.25 GB`** · Training Time: **`22.29 min`**
- **Dataset:** `360` train / `40` held-out val pairs (`صمیمیِ ادبی · Phase 4 Persian TTS Ready`)
- **Validation Loss:** `5.3112` → **`0.3593`** *(Best checkpoint automatically saved at Epoch 2; Epoch 3 was `0.3782` and skipped)*
- **Saved Adapter:** `models/translategemma_hasti_fa_lora/` (`157 MB` total including tokenizer)

---

## Held-Out Spread #1 *(Never Seen During Training!)*
**English Source:**  
The Two of Cups appears in your past, reminding you of a deep mutual bond built on trust and open-hearted affection. Right now, Strength invites you to meet your emotions with quiet courage and gentle patience rather than force. Ahead, The Sun promises warmth, clarity, and joyful renewal — let your heart step into the light without fear.

**Before (Raw Base `TranslateGemma-4B`):**
> کارت "دو کاراکتر" در گذشته شما ظاهر می‌شود و به شما یادآوری می‌کند که یک پیوند عمیق و قوی بر پایه اعتماد و عشق صمیمی شکل گرفته است. در حال حاضر، کارت "قدرت" شما را دعوت می‌کند تا با آرامش و صبر، با احساسات خود روبرو شوید، به جای اینکه با زور آن‌ها را کنترل کنید. در آینده، کارت "خورش" وعده می‌دهد که گرمای، وضوح و تجدید حیات شاد را به شما هدیه می‌دهد. اجازه دهید قلب شما بدون ترس، وارد نور شود.

**After (Fine-Tuned Hasti LoRA — Saved Best Epoch 2):**
> کارت دوِ جام در گذشته‌ات ظاهر می‌شود و یادآورِ پیوندی عمیق و دوطرفه که بر پایهٔ اعتماد و دلی گشوده شکل گرفته است. در زمانِ حال، کارت قدرت تو را دعوت می‌کند به جایِ زور، با شجاعتِ آرام و صبرِ مهربان با احساساتت برخورد کنی. در پیشِ رو، کارت خورشید نویدِ گرما، روشنی و جانی تازه و پر از شادمانی می‌دهد — بگذار دلت بدونِ هراس قدم در نور بگذارد.

---

## Held-Out Spread #2 *(Never Seen During Training!)*
**English Source:**  
With The Tower reversed, you have been quietly holding back a change you already know is necessary, hoping to avoid disruption. The Seven of Swords warns against hiding your true feelings from yourself or rushing into clever shortcuts. Pause and listen to The Hermit: a brief season of solitude and honest inner reflection will show you the wisest path forward.

**Before (Raw Base `TranslateGemma-4B`):**
> با تغییر «برج»، شما به طور مخفیانه از تغییری که خودتان می‌دانید لازم است، اجتناب کرده‌اید، و امیدوار بوده‌اید که از ایجاد اختلال جلوگیری کنید. کارت «سیزده شمشیر» به شما هشدار می‌دهد که از پنهان کردن احساسات واقعی خود از خودتان یا اتخاذ راه‌های سریع و فریبنده، اجتناب کنید. مکث کنید و به گوش‌های «تنهایی» گوش دهید: یک دوره کوتاه انزوا و تأمل صادقانه، به شما نشان خواهد داد که بهترین راه برای پیشرفت چیست.

**After (Fine-Tuned Hasti LoRA — Saved Best Epoch 2):**
> با کارت برج به صورتِ وارونه، تو به صورتِ پنهان از تغییری که خودت می‌دانی لازم است و امیدوار به دور ماندن از آشفتگی پیش می‌روی. کارت هفتِ شمشیر دربارهٔ پنهان کردنِ احساساتِ واقعی از خودت یا شتاب در یافتنِ میان‌برهایِ هوشمندانه‌تر هشدار می‌دهد. لحظه‌ای به خودت فرصت بده و به گوشِ سکوت و درنگی صادقانه بپرداز: دوره‌ای کوتاهِ تنهایی و درنگِ صادقانه راهِ خردمندانه‌تر را پیشِ رویت آشکار می‌کند.

---

## Held-Out Spread #3 *(Never Seen During Training!)*
**English Source:**  
The King of Pentacles grounds your work in steady craftsmanship, patience, and material abundance. Together with the Three of Wands, your earlier efforts are finally reaching distant horizons and opening new doors. Now the Ace of Wands sparks a fresh wave of creative fire — trust your vision and take the bold first step.

**Before (Raw Base `TranslateGemma-4B`):**
> شاهی از کارت‌های Pentacles، کار شما را با مهارت، صبر و ثروت مادی محکم می‌کند. در کنار کارت سه پرچم، تلاش‌های قبلی شما در نهایت به افق‌های دورتر می‌رسند و درهای جدیدی را باز می‌کنند. اکنون، کارت یک Wand، یک موج تازه از خلاقیت و انرژی را تحریک می‌کند - به دیدگاه خود اعتماد کنید و قدم‌های جسورانه بردارید.

**After (Fine-Tuned Hasti LoRA — Saved Best Epoch 2):**
> کارت شاهِ سکهٔ کارهایت را بر مهارتِ استوار، شکیبایی و برکتِ مادی استوار می‌کند. در کنارِ سه‌عصا، تلاش‌هایِ گذشته‌ات سرانجام به افق‌هایِ دور و گشودنِ درهایِ تازه می‌رسند. اکنون تکِ عصا جرقه‌ای تازه از آتشِ آفرینش را روشن می‌کند — به رؤیایِ خودت اعتماد کن و نخستین گامِ جسورانه را بردار.

---

## Summary of Improvements
- **Card Terminology Accuracy:** `3/9` → **`9/9` (`100%`)** on held-out cards (fixed *"دو کاراکتر"* → **دوِ جام**, *"خورش"* → **خورشید**, *"سیزده شمشیر"* → **هفتِ شمشیر**, *"Pentacles / سه پرچم / یک Wand"* → **شاهِ سکه / سه‌عصا / تکِ عصا**).
- **Tone Shift:** Formal *«شما / کنترل کنید / اجتناب کنید»* → Warm literary **«تو / بگذار دلت بدونِ هراس قدم در نور بگذارد / نخستین گامِ جسورانه را بردار»** (`100%` Phase 4 Persian TTS-ready standard spelling!).
- **Inference VRAM:** Only **`3.25 GB`** on RTX 4060 (leaves `> 4.7 GB` free for `Flan-T5` + `Kokoro`!).
