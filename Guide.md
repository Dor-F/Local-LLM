## פתיח - הכרת הפרויקט והארכיטקטורה.

מדריך זה מסביר על כיצד להתקין ולהריץ LLM עד לקבלת תוצר המדמה את הממשק הweb של chatgpt.
אסביר כיצד להריץ מודלים לוקאלית על המחשב בעזרת ollama, ליצור api אחיד בעזרת LiteLLM לתקשר איתם ולחבר אותם לui יפה של open WebUI. 

### אז לפני הכל למה רוצה להריץ LLM לוקלית?
יש לזה מספר סיבות :
1. סקרונות ,מעניין אותי כיצד מכנים את הנקניקיות . איך המודלים בנוים ,אפשרות לבנות Agents ותהליכי AI עצמאיים.
2. פרטיות, אם נמשיך עם אנלוגית הנקניקיות, אני אישית מעדיף להכין בבית שלי מקום שאני יודע שהוא נקי ובטוח ושלא יעשו שום דבר עם המידע שלי.                                                                                 הנקודה הזה מקבילה גם לחברות בריאות \ בנקים שהמידע הפנימי שלהם רגיש אז הרצת מודלים על חומרה שלהם מאפשרת רמת פרטיות שאי אפשר לחלום עליה בענן (או שבכלל מתאפשרת בסביבה מנותקת מהרשת).
3. לחסוך כסף ,נכון הביצועים של המחשב שלי היו חלשים בכמה וכמה מה DC של חברת הייטק אבל - אין תשלום לפי מספר Tokens או API Calls כלומר שימוש בלתי מוגבל מבחינת כמות הבקשות.
4. עצמאות,אני לא תלוי ב-OpenAI, Anthropic או ספק אחר לכן אין חשש משינוי מחירים, הגבלות שימוש, סגירת API או חסימת גישה.
ועוד ועוד סיבות נהדרות.

### הכרה של המחשב שלי ושיקולים שגרמו לי לבחור את התוכנות הללו.

[[arch]]
#### נתחיל מהמחשב שלי:

אני מריץ ביום יום arch כבר קרוב לשנה, למה?
-  שליטה מלאה – אני בוחר איזו סביבת שולחן עבודה, אילו תוכנות ואילו שירותים יפעלו.
-  מערכת מינימליסטית – אני מתקין רק את מה שאני באמת צריך, בלי הרבה תוכנות מיותרות שמגיעות מראש.
-  למידה אמיתית ועמוקה של linux

#### החומרה שלי:

| Part | Type                | Specs      |
| ---- | ------------------- | ---------- |
| CPU  | Ryzen 5 5600X       | -          |
| GPU  | Radeon RX 6700 XT   | 12GB GDDR6 |
| RAM  | 2x XPG Spectrix 8GB | DDR4 3600  |

#### על פי הנתנונים האלה אשתמש ב4 מודלים:

| מודל        | תמונות | תכנות    | עומס על המחשב | מתי ישומש?                                                                                                                                   |
| ----------- | ------ | -------- | ------------- | -------------------------------------------------------------------------------------------------------------------------------------------- |
| Qwen3 8B    | לא     | טוב      | נמוך          | עוזר אישי מהיר לעבודה בסיסית בלי תמונות.                                                                                                     |
| Qwen3.5 9B  | כן     | טוב מאוד | בינוני        | כמעט לכל דבר: צ'אט, עבודה, תמונות ותכנות.                                                                                                    |
| Qwen3 14B   | לא     | טוב מאוד | גבוה          | כשאני מרגיש סבלני ורוצה לקבל תשובה איכותית ומפורטת.                                                                                          |
| Qwen3.8 27B | כן     | מתקדם    | גבוה בקטע אחר | אני היה כנה המודל הזה כבד מידי לחומרה שלי ,אולי אשתמש למשימות קשות במיוחד אבל המטרה העיקרית זה מחקר לראות עד כמה טוב אני יכול להריץ אותו :). |

### מה עומדת להיות הארכיטקטורה?

![[Pasted image 20261223234235.png]]

### למה בחרתי ב־Ollama, LiteLLM ו־Open WebUI?

#### 1. Ollama - מנוע הרצת המודלים

אני משתמש ב־Ollama כדי להוריד, לנהל ולהריץ מודלי AI מקומיים על המחשב שלי.
יתרונות: 
א. פשוט להתקנה ולשימוש. 
ב. תומך בהרבה מאוד מודלים. 
ג. אני יודע בוודאות שהוא מאפשר שימוש בAMD GPU. 
ד. מיועד להשתלב בתשתיות ובאפליקציות.

אלטרנטיבות: 
א. LM Studio - סביבת עבודה טובה למודלים (האופציה השנייה שלי) ,Ollama משתלב יותר טוב בתשתיות ובאפליקציות על פי דעתי. 
ב. llama.cpp - ביצועים ושליטה מתקדמת, אבל דורש יותר התעסקות בהגדרות ממה שאני רוצה כרגע . 
ג. vLLM - מתאים בעיקר לשרתים חזקים ולעומסי עבודה גדולים פחות למחשב אחד :(.

#### 2. LiteLLM - מנהל ומתווך בין מודלים

אני משתמש ב־LiteLLM כדי לרכז את כל ספקי הAI במקום אחד.

יתרונות:
א. מחבר בין Ollama, Gemini ו־Groq.
ב. מאפשר API אחיד. 
ג. מאפשר לנהל מפתחות API. 
ד. מאפשר להוסיף ולהחליף מודלים בלי לשנות את הממשק.

אלטרנטיבות:
א. שימוש ישיר ב-API של Ollama - פשוט יותר, אבל אין לי נקודת ניהול אחידה לכל הספקים. 
ב. Kong - שער API כללי, אבל דורש יותר הגדרות לניהול ספקי LLM. 

#### 3. Open WebUI - ממשק המשתמש

אני משתמש ב-Open WebUI כדי לדבר עם המודלים דרך ממשק דמוי ChatGPT.

יתרונות: 
א. ממשק נוח ומוכר. 
ב. תמיכה בשיחות ובהיסטוריה. 
ג. תמיכה בתמונות ובקבצים. 
ד. חיבור למודלים מקומיים ולספקים חיצוניים דרך API.

אלטרנטיבות: 
א. Alpaca - אפליקציית Desktop נוחה, אבל פחות מתאימה למערכת מרכזית עם כמה ספקים. 
ב. AnythingLLM - מצוינת לעבודה עם מסמכים ו־RAG, אבל פחות מתמקדת בחוויית צ'אט כללית. 
ג. LibreChat - עשירה בתכונות (האופציה השניה), אבל דורשת יותר תחזוקה והגדרות משרציתי לפרויקט.

#### למה דווקא השילוב הזה?

| תוכנה      | התפקיד שלה במערכת        |
| ---------- | ------------------------ |
| Ollama     | מריץ את המודלים          |
| LiteLLM    | מנהל את החיבורים והבקשות |
| Open WebUI | מאפשר לי לדבר עם המודלים |

הסיבה העיקרית לבחירה: אני מקקים מערכת AI מקומית, עם אפשרות להוסיף שירותי ענן, ממשק נוח וניהול מרכזי של המודלים – בלי להיות תלוי בספק אחד.

##  1 : התקנה של Ollama והרצה בסיסית של מודלים.

1. נתחיל מישור קו על החבילות שיש לי כבר במחשב
```
sudo pacman -Syu
```

2. נתקין עכשיו vulkan-radeon vulkan-tools Ollama
```
sudo pacman -S ollama ollama-vulkan vulkan-radeon vulkan-tools 
```

מה כל אחד עושה?
על ollama כבר עברנו.
אז נתחיל מ vulkan-radeon שהוא דרייבר שמאפשר לGPU שלי לעבוד עם Vulkan מה זה Vulkan?
ה-API שמאפשר לתוכנות להשתמש בGPU לצורך חישובים ועיבוד גרפי.
מה זה vulkan-tools? כלי בדיקה שבעזרתו שVulkan והGPU עובדים כמו שצריך.
ולאחרון חביב ollama-vulkan מחבר בין הOllama לVulkan שדואג שהמודלים ירוצו על הGPU.

 3. נאאנבל הרצה של ollama 
```
sudo systemctl enable --now ollama
```

4. ונתחיל לקנפג את ההרצה של ollama
```
sudo systemctl edit ollama
```
יפתח לנו מסמך yaml קונפיגורציה להרצה של ollama. 
(באופן דיפולטי פותח בnano)
5. אני מוסיף את המשתנים הבאים:
```
[Service]
Environment="OLLAMA_MODELS=/home/dor/Crucial-SSD/LLMs"
Environment="OLLAMA_VULKAN=1"
Environment="OLLAMA_CONTEXT_LENGTH=16384"
Environment="OLLAMA_HOST=0.0.0.0:11434"
```

| משתנה                                       | חובה? | מה עושה?                                                   |
| ------------------------------------------- | ----- | ---------------------------------------------------------- |
| "OLLAMA_VULKAN=1"                           | כן    | מפעיל תמיכה ב־Vulkan עבור כרטיס AMD.                       |
| "OLLAMA_CONTEXT_LENGTH=16384"               | כן    | מגדיר חלון הקשר של 16K טוקנים.                             |
| "OLLAMA_HOST=0.0.0.0:11434"                 | כן    | מאפשר חיבורים ל־Ollama דרך litellm.                        |
| "OLLAMA_MODELS=/home/<מש>/Crucial-SSD/LLMs" | לא    | אני רוצה לשמור את המודלים בכונן אחר במקום ברירת המחדל.<br> |

כדי שOllama יוכל להשתמש בתקייה הזו באופן מלא דאגתי לתת לו את ההרשאות.
```
sudo chown -R ollama:ollama /home/<מש>/Crucial-SSD/LLMs
sudo setfacl -m u:ollama:--x /home/<מש> /home/<user>/Crucial-SSD
```
ה-chown נותן ל-ollama בעלות על תיקיית המודלים.
וה-setfacl מאפשר לו רק לעבור  דרך התיקיות שמעליה, בלי לראות את רשימת הקבצים בהן.
אם זה היה בכונן הראשי שלי הייתי צרף אותו לקבוצה ונתן לו את ההרשאות המתאימות.

6. נשמור ונסגור אחרי שהוספנו את המשתנים:
```
Ctrl + o
Enter 
Ctrl + x
```

7. עכשיו נתחיל הרצה של ollama עם הקוגנפיגורציה החדשה:
```
sudo systemctl daemon-reload
sudo systemctl restart ollama
```

8. עכשיו נתקין את המודלים שלנו:
```
ollama pull qwen3:8b
ollama pull qwen3.5:9b
ollama pull qwen3:14b
ollama pull qwen3.8:27b
```

9. כשזה יסיים להוריד נריץ:
```
ollama list
```
לראות את המודלים שהורדנו.

10. הגענו לשלב שאפשר להתחיל לדבר איתם:
```
ollama run qwen3:8b
```
יאפשר לנו להתחיל לדבר עם המודל, תגידו שלום (אני ממליץ לבקש סיפור פנטזיה באורך 500 מילים על אביר יפה תואר בשם דור עם סוף טוב).

11. עד שהמודל יכתוב לנו אפשר להריץ בטרמיל נוסף:
```
systemctl status ollama --no-pager
```
לראות את מידע על הריצה של המודל עצמו (דברים כמו טוקנים לשניה).

12. וגם:
```
ollama ps
```
מאפשר לראות מידע על הריצה של המודל הזה או על כמה במקביל על ollama. 

עקרונית השלב הזה הוא נקודת עצירה נחמדה.

## 2: התקנה והגדרה של Open WebUI.

עקרונית השלב הקודם הוא נקודת עצירה נחמדה ...
אם אין לכם טעם!.
עכשיו lets make it pretty.

1. נתחיל מההתקנה של התוכנה שאני משתמש הרבה (בנתניה אתה חייב להיות הדוקר).
```
sudo pacman -S docker
sudo systemctl enable --now docker
```
מה זה docker?
בקצרה תוכנה\פלטפורמה המאפשרת הרצה של אפליקציות בcontainerים . 
מה זה containerים?
בקצרה ממש מחשב קטן מבודד ופשוט שרץ על המחשב שלך ומריץ תוכנה.

2. אצור תיקייה לopen webui שהמידע ישמר שם בין צאטים.
```
sudo mkdir -p /mnt/Crucial-SSD/open-webui
```

3. ארים קונטינר בשם open-webui:
```
sudo docker run -d --name open-webui --restart always --network=host -e HOST=127.0.0.1 -e OLLAMA_BASE_URL=http://127.0.0.1:11434 --mount type=bind,source=/mnt/Crucial-SSD/open-webui,target=/app/backend/data ghcr.io/open-webui/open-webui:main

```

| חלק                 | תפקיד                                  |
| ------------------- | -------------------------------------- |
| docker ru           | יוצר ומפעיל Container.                 |
| -d                  | מריץ ברקע.                             |
| --name open-webui   | נותן למכולה שם.                        |
| --restart always    | מפעיל מחדש אוטומטית אם נעצר.           |
| --network=host      | משתמש ברשת של המחשב עצמו.              |
| -e HOST=127.0.0.1   | מגדיר את כתובת ה־Host.                 |
| -e OLLAMA_BASE_URL= | מחבר את Open WebUI ל־Ollama.           |
| --mount             | מחבר תיקייה מהמחשב למכולה.             |
| source=...          | מיקום התיקייה במחשב שלך.               |
| target=...          | מיקום התיקייה בתוך הקונטינר.           |
| ghcr.io/...:main    | כתובת תמונת Docker שממנה נוצרת המכולה. |
4. נריץ את הפקודה הבאה לראות שהכל טוב.
```
sudo docker logs -f open-webui
```

תראו איזה יופי כבר אפשר לגשת לhttp://127.0.0.1:8080 ולראות דף התחברות יפה מאוד תכניסו פרטים ותזכרו אותם.
דרך הדף הזה נדבר דרכו עם המודלים שלנו.
כבר עכשיו אפשר לדבר עם הollama אבל בוא נוסיף דבר אחד באמצע litellm.


## 3: התקנה והגדרה של LiteLLM וחיבור המודלים בAPI.

עכשיו כמו כל בני זוג טובים בואו נעבוד על התקשורת שלנו
בואו נגרום לו לדבר דרך API של LiteLLM.

1. נכין את הסביבה:
```
cd /mnt/Crucial-SSD
mkdir ./LiteLLM
nano ./LiteLLM/config.yaml 
```
מה זה YAML?
שפה פשוטה לכתיבת קובצי הגדרות.

2. מה מכנסים למסמך?
```
model_list:
  - model_name: qwen3-8b
    litellm_params:
      model: ollama_chat/qwen3:8b
      num_gpu: 99
      api_base: http://host.docker.internal:11434

  - model_name: qwen3.5-9b
    litellm_params:
      model: ollama_chat/qwen3.5:9b
      num_gpu: 99
      api_base: http://host.docker.internal:11434

  - model_name: qwen3-14b
    litellm_params:
      model: ollama_chat/qwen3:14b
      num_gpu: 99
      api_base: http://host.docker.internal:11434

  - model_name: qwen3.8-27b
    litellm_params:
      model: ollama_chat/qwen3.8:27b
      api_base: http://host.docker.internal:11434

```
3. נשמור ונסגור:
```
Ctrl + o
Enter 
Ctrl + x
```
הסבר:

| הגדרה         | הסבר קצר                                                                                                                                                                                                 |
| ------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| model_name    | השם שיופיע בממשק לבחירת המוד                                                                                                                                                                             |
| ollama_chat/* | שם המודל כפי שהוא מותקן ב-Olla                                                                                                                                                                           |
| num_gpu: 99 מבקש להשתמש בכמה שיותר מה-GPU. אפשר לראות שב qwen3.8-27b אין אותו ,למה? כהמודל שוקל כ-17GB ושזה יותר ממה שיש לי בGPU, אז הוא עלול לקרוס או להיות איטי מאוד אז אני מעדיף לתת לollama לסדר לבד את החלוקה. מה?  |
| api_base      | כתובת שרת Ollama שאליו LiteLLM מ                                                                                                                                                                         |

4. חשוב!:
```
cd /mnt/Crucial-SSD/LiteLLM/
```
מביך אותי להגיד את כמות הפעמים שהרצתי docker והוא לא זיהה תיקייה כי הייתי בנתיב אחר.


5. ניצור קובץ סביבה:
```
nano /mnt/Crucial-SSD/LiteLLM/.env
```

6. נוסיף את המפתח הפרטי שישומש כאמצעי הזיהוי:
```
LITELLM_MASTER_KEY=LITELLM_KEY
```


7. נשמור את הקובץ ונגביל הרשאות:
```
chmod 600 /mnt/Crucial-SSD/LiteLLM/.env
```
חשוב: לא נשתף את הקובץ או את המפתחות אף פעם.
==🔴פקודות אלו נכתבו בדם!.==

8. נרים את הcontainer של litellm.
```
sudo docker run -d --name litellm -p 4000:4000 --add-host=host.docker.internal:host-gateway -v "/mnt/Crucial-SSD/LiteLLM/config.yaml:/app/config.yaml:ro" --env-file /mnt/Crucial-SSD/LiteLLM/.env ghcr.io/berriai/litellm:1.114.2 --config /app/config.yaml
```
הסבר:

| חלק                                          | הסבר קצר                                                                                       |
| -------------------------------------------- | ---------------------------------------------------------------------------------------------- |
| sudo                                         | הרשאות מנהל.                                                                                   |
| docker run                                   | יצירת והפעלת Container.                                                                        |
| -d                                           | הרצה ברקע.                                                                                     |
| --name litellm                               | שם ה־Container.                                                                                |
| -p 4000:4000                                 | חשיפת פורט 4000 לממשק LiteLLM.                                                                 |
| --add-host=host.docker.internal:host-gateway | מאפשר ל־Container לגשת למחשב המארח.                                                            |
| -v                                           | חיבור קובץ מהמחשב ל־Container.                                                                 |
| config.yaml                                  | קובץ ההגדרות של LiteLLM.                                                                       |
| :ro                                          | הרשאת קריאה בלבד לקובץ.                                                                        |
| -e LITELLM_MASTER_KEY="KEY"                  | הגדרת מפתח סודי לגישה ל־LiteLLM לשמור במקום סודייייייייייייייייייייייייייייייייי!!!!!!!!!!!!!. |
| ghcr.io/berriai/litellm:1.114.2              | תמונת Docker של LiteLLM בגרסה 1.114.2.                                                         |
| --config /app/config.yaml                    | שימוש בקובץ ההגדרות שחיברת                                                                     |
9. בואו נראה מה המצב שלנו עם:
```
sudo docker container ls
```
אתם כנראה תראו משהו כמו 

| CONTAINER ID | IMAGE                              | COMMAND                | CREATED       | STATUS               | PORTS                                                           | NAMES      |
| ------------ | ---------------------------------- | ---------------------- | ------------- | -------------------- | --------------------------------------------------------------- | ---------- |
| 347ac305a6cd | ghcr.io/berriai/litellm:1.114.2    | "/app/docker-entrypo…" | 2 seconds ago | Up 2 seconds         | 3000/tcp, 4001/tcp, 0.0.0.0:4000->4000/tcp, [::]:4000->4000/tcp | litellm    |
| 8ec35708553c | ghcr.io/open-webui/open-webui:main | "bash start.sh"        | 5 hours ago   | Up 5 hours (healthy) |                                                                 | open-webui |

עכשיו לחלק האחרון.
נגש ל`http://127.0.0.1:8080/` בדפדפן האהוב עלינו, בצד שמאל נוכל לראות את השם שלנו נלחץ על זה.
נלך לsettings ונחפש connections.
בדף הזה נחבר את Open WebUI לכל API שאתם לא רוצים דרך litellm.
נלחץ על + ונבחר Open-AI (Chat-Completions).

בURL נשים http://localhost:4000/v1
ובAPI נשים את המפתח שהגדרנו בהרמה של litellm

נשמור ומזל טוב סיימנו, אפשר לחזור למסך הראשי ולהתחיל לדבר.
## בונוס: חיבור Gemini + Groq

==🔵לפני הכל **פרטיות.**==
בשכבה החינמית של Groq\Gemini,  החברות מאחוריהם עשויות להשתמש בפרומפטים לשיפור המוצרים, ובודקים אנושיים עשויים לקרוא אותם.
תזכרו שאם משהו הוא בחינם כנראה המידע שלכם הוא התשלום!.

בפרק הזה נשנה טיפה את הארכיטקטורה ונחבר Gemini + Groq אל Litellm כי הAPI שלהם חינמי.


![[Pasted image 20261224001509.png]]



### שלב 1 - השגת API-KEY 

נתחיל מיצירת API Key לGemini
1. נלך ל:
```
https://aistudio.google.com
```
נתחבר או ניצור חשבון..

2. נלך ל:
```
https://aistudio.google.com/u/1/api-keys
```

3. לחץ הכפתור Create API Key.

נצור פרויקט חדש.
נאשר את יצירת המפתח.
לאחר היצירה יוצג לך API Key, נעתיק אותו ונשים בצד כרגע.


יצירת API Key ל־Groq
1. נלך לאתר:
```
https://console.groq.com
```
נתחבר או ניצור חשבון חדש.

2. ניכנס לעמוד יצירת מפתחות:
```
https://console.groq.com/keys
```

3. נלחץ על הכפתור Create API Key וניתן למפתח שם, לדוגמה:
```
LiteLLM
```

4. נאשר את יצירת המפתח, לאחר היצירה יוצג לנו API Key. נעתיק אותו ונשים בצד כרגע.
### שלב 2 - הכנה של הסביבה

1. נתחיל מלערוך את קובץ הסביבה שיצרנו כבר:
```
nano /mnt/Crucial-SSD/LiteLLM/.env
```

2. נוסיף את המפתחות מהשלב הקודם:
```
GEMINI_API_KEY=GEMINI_KEY
GROQ_API_KEY=YGROQ_KEY
```
נשמור ונצא
### שלב 3 - הוספת המודלים ל־LiteLLM

1. נפתח את קובץ ההגדרות הקיים:

```
nano /mnt/Crucial-SSD/LiteLLM/config.yaml
```

2. נוסיף את שני המודלים תחת `model_list`, לצד ארבעת המודלים שכבר שם.

```
  # Gemini תמונות וטקסט
  - model_name: gemini
    litellm_params:
      model: gemini/gemini-3.8-flash
      api_key: os.environ/GEMINI_API_KEY

  # Groq מהירות
  - model_name: groq
    litellm_params:
      model: groq/gpt-oss-120b
      api_key: os.environ/GROQ_API_KEY
```

הסבר קצר:

|הגדרה|משמעות|
|---|---|
|model_name|השם שיופיע בבחירת המודל.|
|gemini/|ספק Google Gemini.|
|groq/|ספק Groq.|
|api_key|מפתח הגישה לספק.|

### שלב 4 - הפעלה מחדש של Docker

מכיוון שהוספנו משתני סביבה חדשים, צריך ליצור מחדש את Container .
1. נמחק את ה־Container הקודם:

```
sudo docker rm -f litellm
```

2. נפעיל מחדש עם קובץ המפתחות המעודכן:
```
sudo docker run -d --name litellm -p 4000:4000 --add-host=host.docker.internal:host-gateway -v "/mnt/Crucial-SSD/LiteLLM/config.yaml:/app/config.yaml:ro" --env-file /mnt/Crucial-SSD/LiteLLM/.env ghcr.io/berriai/litellm:1.114.2 --config /app/config.yaml
```

3. נבדוק שהוא פועל:
```
sudo docker logs -f litellm
```

### שלב 5 - בדיקת החיבור

1. כדי לראות את המודלים שהגדרנו.

```
curl http://localhost:4000/v1/models \
  -H "Authorization: Bearer LITELLM_KEY"
```

2. אפשר גם לבדוק בקשת צאט לGemini:
```
curl http://localhost:4000/v1/chat/completions \
  -H "Authorization: Bearer LITELLM_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "model": "gemini",
    "messages": [
      {"role": "user", "content": "היי מי אתה"}
    ]
  }'
```

### שלב 6 - חיבור Open WebUI

כבר הגדרנו את זה אז רק נרענן, נלך לsettings ונחפש connections.
בדף הזה נראה http://localhost:4000/v1 שהגדרנו כבר נלחץ על ההגדרות ,נרענן וסיימנו.

התוצאה הסופית:

| מודל        | סוג   |
| ----------- | ----- |
| Qwen3 8B    | מקומי |
| Qwen3.5 9B  | מקומי |
| Qwen3 14B   | מקומי |
| Qwen3.8 27B | מקומי |
| Gemini      | ענן   |
| Groq        | ענן   |
