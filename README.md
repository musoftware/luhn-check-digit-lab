# Luhn Check Digit Lab

## بالعربي

أداة تعليمية بتشرح إزاي مجموع التحقق يلقط غلطة في رقم واحد، من غير ما يكلم بنك أو يبعت أي بيانات. الفكرة من [الريل](https://www.instagram.com/reel/Dg0G335IxO3/).

**استخدم أرقام تجريبية بس. ما تكتبش رقم بطاقة حقيقية أو رقم IMEI لجهازك.** البرنامج ما بيخزّنش المدخلات، لكن النتيجة بتعرض كل الأرقام على الشاشة وممكن تفضل في سجل الطرفية.

### شغّلها

محتاج Python 3.10 أو أحدث، من غير مكتبات إضافية. الأمر هيسألك عن الرقم التجريبي:

```sh
python luhn_lab.py trace card
python luhn_lab.py trace imei
python luhn_lab.py correct card
python -m unittest discover -s tests -v
```

جرّب رقم بيئة الاختبار العامة من Stripe: `4242 4242 4242 4242`. بدّل آخر رقم من 2 إلى 3 وجرّب وضع `correct`. في وضع IMEI جرّب المثال الاصطناعي `000000001234566`؛ مش رقم جهاز حقيقي. وضع البطاقة بيقبل من 13 لـ19 رقم كحدود للأداة، مش كقائمة بأطوال البطاقات المعتمدة.

### الحساب والمعنى

ابدأ من اليمين: سيب آخر رقم زي ما هو، وضاعف كل رقم تاني. لو الناتج أكبر من 9، اطرح 9، وده نفس جمع رقمي الناتج. اجمع المساهمات: لو باقي القسمة على 10 يساوي صفر، الرقم يعدّي اختبار Luhn. الأداة بتعرض الحساب في جدول من الشمال لليمين، مع الناتج الخام والمساهمة والمجموع التراكمي.

اكتشاف تبديل رقمين مش مضمون: `380` يعدّي و`830` لأ، لكن `091` و`901` الاتنين يعدّوا. وضع `correct` بيعرض كل تغيير محتمل في خانة واحدة يخلي الحساب يعدّي. كل سطر بديل مستقل، ومفيش طريقة من الحساب لوحده تعرف أي خانة اتكتبت غلط.

النتيجة بتأكد الحساب بس. ما بتثبتش إن البنك أصدر البطاقة أو إنها شغّالة أو فيها رصيد، ولا إن رقم IMEI مرتبط بجهاز حقيقي.

## English

An offline teaching tool for the checksum illustrated in [the reel](https://www.instagram.com/reel/Dg0G335IxO3/). It shows why a one-digit typo can be caught without contacting a bank.

**Use synthetic examples only. Do not enter a real card number or your device's IMEI.** The program does not save inputs or send them anywhere, but the trace displays all digits and can remain in terminal scrollback or redirected output.

### Run it

Python 3.10 or later. No dependencies. The commands prompt for sample digits:

```sh
python luhn_lab.py trace card
python luhn_lab.py trace imei
python luhn_lab.py correct card
python -m unittest discover -s tests -v
```

Try `4242 4242 4242 4242`, a published [Stripe sandbox number](https://docs.stripe.com/testing). Change the last digit to `3` to see a failed trace and the correction candidates. For IMEI mode, `000000001234566` is an arithmetic fixture with an all-zero type allocation prefix, not a device identifier. Card mode accepts 13 to 19 digits as a scope choice, not an issuer check. IMEI mode requires exactly 15 digits. Spaces and hyphens are ignored.

### Read the trace

Count from the right with the rightmost check digit left unchanged. Double every second digit. If a doubled result is greater than 9, subtract 9, which is equivalent to summing its two digits. Add the contributions. The checksum passes if the sum modulo 10 is zero. The rows display left-to-right positions, the doubling flag, the raw result, the contribution, and the running sum.

Luhn detects every single-digit substitution, but not every swap. `380` passes and `830` fails; both `091` and `901` pass. Correction mode lists all one-position substitutions that would pass. Each row is a separate candidate: the checksum cannot identify which digit was actually mistyped or whether there were multiple errors.

A checksum pass verifies the arithmetic, not that a card was issued, is active, has available funds, or can be charged. It does not verify that an IMEI belongs to a device. See [Stripe's explanation of Luhn](https://stripe.com/resources/more/how-to-use-the-luhn-algorithm-a-guide-in-applications-for-businesses).
