# Звіт до лабораторної роботи 02

**Тема:** Налаштування середовища розробки та Git workflow

**Виконав:** Рудковський Сергій, група ІПЗ-22

**Репозиторій:** https://github.com/xx1x1x2x/opi-labs-ipz22

**Рівень:** 3 (високий)

---

## 1. Індивідуальне налаштування Git

```bash
git --version
git config --global user.name "Рудковський Сергій"
git config --global user.email "rudkovskijsergij52@gmail.com"
git config --global init.defaultBranch main
git config --global pull.rebase false
```

SSH-доступ налаштовано через пару ключів ed25519; перевірка виконується командою
`ssh -T git@github.com`.

## 2. Робота з локальним репозиторієм

```bash
git init
git add README.md
git commit -m "docs: add README"
git log --oneline
```

Базові операції (`init`, `status`, `add`, `commit`, `push`, `pull`) відпрацьовано
на навчальному репозиторії. Основна гілка — `main`.

## 3. Командна робота (GitHub Flow)

- створення гілок для кожної функції: `git switch -c feature/rest-api`,
  `feature/tests`, `feature/docker`;
- Pull Request для кожної завершеної функції з описом змін та рев'ю;
- після схвалення — злиття в `main`, оновлення локальної копії
  (`git switch main`, `git pull`), видалення тимчасової гілки;
- робота з Issues: завдання на кожну функцію, у Pull Request — `Closes #N`.

## 4. Вирішення конфлікту злиття

Конфлікт виник у `README.md`, коли двоє учасників змінили один і той самий рядок.

```bash
git switch feature/rest-api
git fetch origin
git merge origin/main
# Conflict (content): Merge conflict in README.md

git status
# Виправлення файлу: видалено маркери <<<<<<<, =======, >>>>>>>
git add README.md
git commit -m "fix: resolve merge conflict in README.md"
git push origin feature/rest-api
```

Конфлікт вирішено вручну шляхом об'єднання обох варіантів тексту.

## 5. Професійні практики (рівень 3)

- створено `.gitignore` для Python-проєкту (`__pycache__/`, `*.pyc`, `.venv/`,
  `.env`, `*.db`, `.vscode/`);
- коміти оформлено за Conventional Commits (`docs:`, `feat:`, `test:`, `build:`);
- створено GitHub Release `v1.0.0` з описом змін;
- репозиторій публічний, містить README з інструкціями та CHANGELOG.md.

## 6. Висновки

Опановано базові та командні практики Git: гілкування, Pull Request, рев'ю,
вирішення конфліктів, Issues та релізи. Налаштовано професійне середовище
розробки, яке використовується в наступних лабораторних роботах.
