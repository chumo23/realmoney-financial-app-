# Put CapitalWorld on GitHub

The project already has its history in Git on your PC. These steps copy it to a private GitHub repository. Git is already installed.

**What gets uploaded:** the code, the documents and their history. **What doesn't:** your real records, which are outside the project folder.

## 1. Make an empty private repository

1. Sign in at [github.com](https://github.com), or create a free account.
2. Open [github.com/new](https://github.com/new).
3. Name it `capitalworld`.
4. Choose **Private**.
5. Leave the README, .gitignore and licence options off. The repository has to be empty.
6. Press **Create repository**.

## 2. Add the guide

`README.md` and `docs\guide` must be in `D:\Mo.Finance`. Open PowerShell and run:

```powershell
cd D:\Mo.Finance
git add README.md docs/guide
git commit -m "Add the full guide"
```

**Don't use `git add .`** The folder also holds old trial files that don't belong on GitHub.

## 3. Upload

Replace `YOUR-NAME` with your GitHub username.

```powershell
git remote add origin https://github.com/YOUR-NAME/capitalworld.git
git push -u origin main
```

A browser window asks you to sign in to GitHub the first time. Then refresh the repository page. The guide appears below the list of files.

## 4. Later changes

After a new version is committed on your PC, run `git push` in the same folder.

## If something goes wrong

| Message | What to do |
|---|---|
| `remote origin already exists` | Run `git remote set-url origin https://github.com/YOUR-NAME/capitalworld.git`, then push again |
| `Repository not found` | Check the username and spelling, and that you signed in to the right account |
| `rejected` with `fetch first` | The repository was not empty. Delete it on GitHub, make an empty one, and push again |

## Before you ever make it public

- The full history becomes public, including older versions of every file.
- Some documents describe your PC and your other projects. Have them checked first.
- There is no licence yet, so others may look but have no clear permission to reuse the code.
- Never upload records, backups or passphrases, even to a private repository.
