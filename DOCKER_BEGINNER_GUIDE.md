# 🐳 מדריך Docker לחסרי נסיון - התחלה מהיר

## 🎯 מה זה Docker ולמה אני צריך אותו?

**Docker** זה כמו "קופסה וירטואלית" שמכילה את כל האפליקציה שלך - הקוד, מסד הנתונים, וכל מה שצריך.
במקום להתקין הכל במחשב שלך, Docker מריץ הכל בתוך "קונטיינרים" נפרדים.

**יתרונות:**
✅ לא מבלגן את המחשב שלך
✅ עובד זהה על כל מחשב
✅ קל להתקין ולהסיר
✅ בטוח יותר

**דמיון פשוט:**
חשוב על Docker כמו על משאית מכולות. כל מכולה (Container) מכילה אפליקציה שלמה עם כל מה שהיא צריכה, וכולן יכולות לנסוע יחד על אותה משאית (המחשב שלך).

---

## 📋 דרישות מערכת

### Windows:
- ✅ Windows 10/11 (64-bit)
- ✅ 4GB RAM מינימום (8GB מומלץ)
- ✅ 20GB שטח פנוי בדיסק
- ✅ Virtualization מופעל בBIOS (בדרך כלל מופעל אוטומטית)

### Mac:
- ✅ macOS 10.15 או חדש יותר
- ✅ 4GB RAM מינימום (8GB מומלץ)
- ✅ 20GB שטח פנוי בדיסק

### Linux:
- ✅ Ubuntu 18.04+ / CentOS 7+ / Debian 9+
- ✅ 4GB RAM מינימום
- ✅ 20GB שטח פנוי בדיסק

---

## 🔽 התקנת Docker Desktop

### 🪟 **Windows - מדריך צעד אחר צעד:**

#### שלב 1: בדיקת מערכת
1. **לחץ** `Win + R`
2. **הקלד** `winver` ולחץ Enter
3. **ודא** שיש לך Windows 10 build 19041+ או Windows 11

#### שלב 2: הורדה
1. **פתח דפדפן** ולך לאתר: https://www.docker.com/products/docker-desktop/
2. **לחץ** על הכפתור הכחול **"Download for Windows"**
3. **המתן** עד שהקובץ `Docker Desktop Installer.exe` יסיים להוריד
4. **שמור** את הקובץ (בדרך כלל בתיקיית Downloads)

#### שלב 3: התקנה
1. **מצא** את הקובץ שהורדת (Docker Desktop Installer.exe)
2. **לחץ ימני** על הקובץ ובחר **"Run as administrator"** (הרץ כמנהל)
3. **אם מופיע אזהרה אבטחה** - לחץ "Yes"
4. **בחר** את האפשרויות:
   - ✅ **סמן** "Use WSL 2 instead of Hyper-V" (אם מופיע)
   - ✅ **סמן** "Add shortcut to desktop"
5. **לחץ** "OK" והמתן להתקנה (5-10 דקות)
6. **כשמסיים** - לחץ "Close and restart" ו**אתחל את המחשב**

#### שלב 4: הפעלה ראשונית
1. **אחרי אתחול** - פתח Docker Desktop מהשולחן או מתפריט Start
2. **אם מופיע "Docker Subscription Service Agreement"** - לחץ "Accept"
3. **אם מבקש הרשמה** - לחץ "Skip" (אפשר לדלג)
4. **המתן** עד שתראה "Docker Desktop is running" עם סמן ירוק
5. **סגור** את החלון (Docker ימשיך לרוץ ברקע)

### 🍎 **Mac - מדריך צעד אחר צעד:**

#### שלב 1: זיהוי סוג המעבד
1. **לחץ** על סמל Apple 🍎 בפינה השמאלית
2. **בחר** "About This Mac"
3. **חפש** את "Processor" או "Chip":
   - **אם כתוב** "Intel" - יש לך Intel Mac
   - **אם כתוב** "Apple M1" או "Apple M2" - יש לך Apple Silicon

#### שלב 2: הורדה
1. **לך** לאתר: https://www.docker.com/products/docker-desktop/
2. **בחר** את הגרסה הנכונה:
   - **Intel Mac**: לחץ "Download for Mac (Intel)"
   - **Apple Silicon (M1/M2)**: לחץ "Download for Mac (Apple Chip)"
3. **המתן** עד שהקובץ `.dmg` יסיים להוריד

#### שלב 3: התקנה
1. **לחץ זוגי** על הקובץ `.dmg` שהורדת
2. **חלון התקנה ייפתח** - תראה אייקון Docker ותיקיית Applications
3. **גרור** את אייקון Docker לתיקיית Applications
4. **המתן** עד שההעתקה מסתיימת
5. **סגור** את חלון ההתקנה

#### שלב 4: הפעלה ראשונית
1. **פתח** Applications (Finder → Applications)
2. **מצא** ולחץ זוגי על Docker
3. **אם מופיע אזהרה** "Docker is an app downloaded from the internet" - לחץ "Open"
4. **הזן** את סיסמת המנהל שלך כשמתבקש
5. **אשר** הרשאות נוספות אם נדרש
6. **המתן** עד שתראה "Docker Desktop is running"

### 🐧 **Linux (Ubuntu) - מדריך מפורט:**

#### שלב 1: פתיחת Terminal
- **לחץ** `Ctrl + Alt + T` לפתיחת Terminal

#### שלב 2: הכנת המערכת
```bash
# עדכון רשימת החבילות
sudo apt update

# התקנת כלים נדרשים
sudo apt install -y apt-transport-https ca-certificates curl software-properties-common
```

#### שלב 3: הוספת מפתח Docker
```bash
# הורדת והוספת המפתח הרשמי של Docker
curl -fsSL https://download.docker.com/linux/ubuntu/gpg | sudo gpg --dearmor -o /usr/share/keyrings/docker-archive-keyring.gpg
```

#### שלב 4: הוספת מאגר Docker
```bash
# הוספת מאגר Docker לרשימת המקורות
echo "deb [arch=$(dpkg --print-architecture) signed-by=/usr/share/keyrings/docker-archive-keyring.gpg] https://download.docker.com/linux/ubuntu $(lsb_release -cs) stable" | sudo tee /etc/apt/sources.list.d/docker.list > /dev/null
```

#### שלב 5: התקנת Docker
```bash
# עדכון רשימת החבילות מחדש
sudo apt update

# התקנת Docker
sudo apt install -y docker-ce docker-ce-cli containerd.io docker-compose-plugin

# בדיקה שהתקנה הצליחה
sudo docker --version
```

#### שלב 6: הגדרת הרשאות
```bash
# הוספת המשתמש שלך לקבוצת docker (כדי לא להזדקק ל-sudo)
sudo usermod -aG docker $USER

# הפעלת הקבוצה החדשה
newgrp docker

# בדיקה ללא sudo
docker --version
```

---

## ✅ בדיקה שDocker עובד

### שלב 1: פתיחת Command Line
- **Windows**:
  - לחץ `Win + X` ובחר **"Windows PowerShell"**
  - או לחץ `Win + R`, הקלד `powershell` ולחץ Enter
- **Mac**:
  - לחץ `⌘ + Space`, הקלד **"Terminal"** ולחץ Enter
  - או Applications → Utilities → Terminal
- **Linux**:
  - לחץ `Ctrl + Alt + T`

### שלב 2: בדיקת גרסה
**הקלד את הפקודה:**
```bash
docker --version
```

**תוצאה צפויה:**
```
Docker version 24.0.6, build ed223bc
```

**❌ אם מופיע שגיאה:**
- **Windows/Mac**: ודא ש-Docker Desktop פועל (חפש סמן לוויתן ירוק בsystem tray)
- **Linux**: הרץ `sudo systemctl start docker`

### שלב 3: בדיקת מידע מערכת
**הקלד:**
```bash
docker info
```

**תוצאה צפויה (קצרה):**
```
Server:
 Containers: 0
  Running: 0
  Paused: 0
  Stopped: 0
 Images: 0
 Server Version: 24.0.6
...
```

### שלב 4: בדיקת Docker Compose
**הקלד:**
```bash
docker compose version
```

**תוצאה צפויה:**
```
Docker Compose version v2.21.0
```

---

## 🧪 בדיקה מהירה - Hello World

**זה הרגע המרגש! הבדיקה הראשונה שלך!**

**הקלד את הפקודה הזו:**
```bash
docker run hello-world
```

**מה קורה:**
1. Docker מחפש image בשם "hello-world" במחשב שלך
2. לא מוצא, אז הוא מוריד אותו מהאינטרנט
3. יוצר container חדש מה-image הזה
4. מריץ את הcontainer
5. מציג הודעה ויוצא

**אם הכל עובד תראה:**
```
Unable to find image 'hello-world:latest' locally
latest: Pulling from library/hello-world
2db29710123e: Pull complete
Digest: sha256:7d91b69e04a9029b99f3585aaaccae2baa80bcf318f4a5d2165a9898cd2dc0a1
Status: Downloaded newer image for hello-world:latest

Hello from Docker!
This message shows that your installation appears to be working correctly.

To generate this message, Docker took the following steps:
 1. The Docker client contacted the Docker daemon.
 2. The Docker daemon pulled the "hello-world" image from the Docker Hub.
 3. The Docker daemon created a new container from that image which runs the
    executable that produces the output you are currently reading.
 4. The Docker daemon streamed that output to the Docker client, which sent it
    to your terminal.

To try something more ambitious, you can run an Ubuntu container with:
 $ docker run -it ubuntu bash

Share images, automate workflows, and more with a free Docker ID:
 https://hub.docker.com/

For more examples and ideas, visit:
 https://docs.docker.com/get-started/
```

**🎉 מזל טוב! Docker עובד אצלך!**

---

## 🛠️ פתרון בעיות נפוצות

### 🔴 **"Docker Desktop failed to start"**

#### Windows:
**בעיה:** Docker לא נפתח בכלל

**פתרונות:**
1. **בדוק Virtualization:**
   - אתחל למחשב ועבור ל-BIOS (לחץ F2/F12/Del בהפעלה)
   - חפש "Virtualization" או "VT-x" ו"VT-d"
   - ודא שהם מופעלים (Enabled)

2. **הפעל WSL2:**
   ```bash
   # פתח PowerShell כמנהל ורוץ:
   wsl --install
   wsl --set-default-version 2
   ```

3. **אתחל את המחשב** ונסה שוב

#### Mac:
**בעיה:** Docker לא נפתח או קורס

**פתרונות:**
1. **ודא הרשאות Admin** - Docker צריך הרשאות מנהל
2. **נסה לאתחל Docker:**
   - סגור Docker לגמרי (לחץ ימני על הסמן ו-"Quit")
   - פתח מחדש מ-Applications
3. **בדוק שטח דיסק** - ודא שיש לפחות 5GB פנויים

### 🔴 **"Permission denied" (Linux)**

**בעיה:** מופיע שגיאת הרשאות כשמנסה להריץ docker

**פתרון:**
```bash
# הוסף את עצמך לקבוצת docker
sudo usermod -aG docker $USER

# התחבר מחדש לקבוצה
newgrp docker

# או פשוט אתחל את המחשב
sudo reboot
```

**בדיקה:**
```bash
# אחרי אתחול, זה צריך לעבוד ללא sudo:
docker run hello-world
```

### 🔴 **Docker Desktop אטי**

**בעיה:** Docker איטי או תוקע

**פתרונות:**

1. **הגדל זיכרון:**
   - פתח Docker Desktop
   - לחץ על ⚙️ (Settings)
   - Resources → Advanced
   - הגדל Memory ל-6GB או יותר
   - לחץ "Apply & Restart"

2. **בדוק מקום בדיסק:**
   - ודא שיש לפחות 10GB פנויים
   - Docker צריך מקום לstorage של images

3. **העבר Docker לדיסק מהיר:**
   - Settings → Resources → Advanced
   - שנה את הנתיב ל-SSD אם יש לך

### 🔴 **"Cannot connect to Docker daemon"**

#### Windows/Mac:
**בעיה:** Docker לא מגיב לפקודות

**פתרון:**
1. **ודא ש-Docker Desktop פועל:**
   - חפש סמן לוויתן ירוק ב-system tray
   - אם אין - פתח Docker Desktop מחדש

2. **המתן להפעלה מלאה:**
   - Docker Desktop לוקח זמן לעלות
   - חכה עד שהסמן נהיה ירוק

#### Linux:
**בעיה:** שירות Docker לא פועל

**פתרון:**
```bash
# בדוק סטטוס השירות
sudo systemctl status docker

# אם לא פועל - הפעל אותו
sudo systemctl start docker

# הפעל אוטומטית בהפעלת המחשב
sudo systemctl enable docker
```

### 🔴 **Images לא מוריד**

**בעיה:** תקוע ב-"Pulling from..." או שגיאת רשת

**פתרונות:**
1. **בדוק חיבור אינטרנט**
2. **נסה מחדש:** `docker pull hello-world`
3. **נקה cache:** `docker system prune -f`

---

## 🎓 מושגי יסוד ב-Docker (הסבר פשוט)

### 📦 **Image (תמונה)**
**מה זה:** זה כמו "תבנית" או "מתכון" של אפליקציה
**דוגמה:** image של WordPress מכיל את כל הקוד של WordPress
**אנלוגיה:** כמו קובץ ISO של Windows - מכיל הכל, אבל עדיין לא מותקן

### 🏃 **Container (קונטיינר)**
**מה זה:** זה Image שרץ בפועל
**דוגמה:** כשאתה מריץ `docker run`, נוצר Container מה-Image
**אנלוגיה:** כמו Windows שמותקן ופועל - האפליקציה החיה

### 📝 **Dockerfile**
**מה זה:** זה קובץ טקסט עם הוראות איך לבנות Image
**דוגמה:** "קח Ubuntu, התקן Python, העתק את הקוד שלי"
**אנלוגיה:** כמו מתכון בישול - צעד אחר צעד איך להכין

### 🎵 **Docker Compose**
**מה זה:** כלי להריץ כמה Containers יחד
**דוגמה:** אפליקציה + מסד נתונים + Redis - הכל יחד
**אנלוגיה:** כמו תזמורת - כל כלי נגינה (Container) עובד יחד

### 🐙 **Docker Hub**
**מה זה:** "חנות אפליקציות" של Docker
**דוגמה:** שם אתה מוצא Images מוכנים של MySQL, Redis, etc.
**אנלוגיה:** כמו Google Play או App Store

---

## 📚 פקודות בסיסיות לזכור

### 👀 **צפייה ומידע**
```bash
# רשימת כל הcontainers הפעילים
docker ps

# רשימת כל הcontainers (כולל עצורים)
docker ps -a

# רשימת images שיש לך במחשב
docker images

# מידע מפורט על המערכת
docker info

# שימוש בדיסק
docker system df
```

### ▶️ **הפעלה ועצירה**
```bash
# הרצת container חדש
docker run <image-name>

# הרצת container עם שם
docker run --name my-container <image-name>

# עצירת container
docker stop <container-name>

# הפעלה מחדש של container עצור
docker start <container-name>

# הפעלה מחדש של container פעיל
docker restart <container-name>
```

### 🗑️ **מחיקה וניקוי**
```bash
# מחיקת container עצור
docker rm <container-name>

# מחיקת image
docker rmi <image-name>

# ניקוי כללי (מוחק containers עצורים ו-images לא בשימוש)
docker system prune

# ניקוי אגרסיבי (מוחק הכל שלא בשימוש)
docker system prune -a
```

### 📥 **הורדה**
```bash
# הורדת image מבלי להריץ
docker pull <image-name>

# הורדת גרסה ספציפית
docker pull nginx:1.20
```

### 🔍 **דיבוג**
```bash
# צפייה בלוגים של container
docker logs <container-name>

# כניסה לתוך container פעיל
docker exec -it <container-name> bash

# בדיקת משאבים בשימוש
docker stats
```

---

## 🏃‍♂️ עכשיו אתה מוכן לפרויקט!

### ✅ **מה השגת:**
- ✅ Docker מותקן ופועל
- ✅ הבנת המושגים הבסיסיים
- ✅ יודע להריץ פקודות בסיסיות
- ✅ יודע לפתור בעיות נפוצות

### 🎯 **הצעדים הבאים:**
1. **חזור למדריך הראשי** של פרויקט Cover Designer
2. **הרץ** את הפרויקט עם `docker-compose`
3. **תתחיל לפתח**!

### 📖 **דוגמה מהירה לפרויקט שלנו:**
אחרי שסיימת כאן, תוכל להריץ:
```bash
# הורדת הפרויקט
git clone <repository>
cd flask

# הרצת כל המערכת בפקודה אחת!
docker-compose -f docker-compose.dev.yml up -d
```

וזהו! כל האפליקציה תעלה אוטומטיט!

---

## 🆘 עזרה נוספת

### 📚 **מדריכים מומלצים:**
- [Docker Official Tutorial](https://docs.docker.com/get-started/)
- [Play with Docker](https://labs.play-with-docker.com/) - תרגול בדפדפן
- [Docker for Beginners](https://docker-curriculum.com/)

### 🔗 **קישורים חשובים:**
- [Docker Hub](https://hub.docker.com/) - מאגר Images
- [Docker Documentation](https://docs.docker.com/)
- [Docker Desktop Troubleshooting](https://docs.docker.com/desktop/troubleshoot/)

### 💬 **קהילות עזרה:**
- [Stack Overflow - Docker Tag](https://stackoverflow.com/questions/tagged/docker)
- [Docker Community Forums](https://forums.docker.com/)
- [Reddit r/docker](https://reddit.com/r/docker)

### 🔧 **כלים מומלצים:**
- **Portainer** - ממשק גרפי לניהול Docker
- **Docker Desktop Dashboard** - מובנה בDocker Desktop
- **VS Code Docker Extension** - אם אתה משתמש ב-VS Code

---

## 🎉 מזל טוב!

**אתה עכשיו יודע להשתמש ב-Docker!**

זה נראה מסובך בהתחלה, אבל ברגע שאתה מתרגל - זה הופך להיות הדרך הכי קלה להריץ אפליקציות.

**זכור:**
- 🐳 Docker זה כמו לגו למתכנתים - בונים דברים מחלקים קטנים שעובדים יחד
- 📦 Images זה תבניות, Containers זה הרצה בפועל
- 🎵 Docker Compose מאפשר להריץ מערכות מורכבות בקלות
- 🆘 תמיד יש עזרה זמינה באינטרנט

**הצעד הבא:** חזור למדריך הראשי ותתחיל להריץ את פרויקט Cover Designer! 🚀

---

*מדריך זה נכתב במיוחד למתחילים. אם יש לך שאלות או הצעות לשיפור, אל תהסס לפנות!*