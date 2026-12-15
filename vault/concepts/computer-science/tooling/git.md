---
title: Git
type: reference
created: 2026-09-10
updated: 2026-12-07
tags: [reference]
status: draft
sources: ["src:98c2fc66e4"]
---

# Git

A working reference for the commands used day to day, and the model underneath them. The [Pro Git book](https://git-scm.com/book/en/v2) is the thorough treatment.

## Initial setup

The first thing to do after installing Git is set a name and email, since every commit is stamped with them. These live in a `gitconfig` file, and there are several levels: `--global` applies to every repository for this user, `--local` only to the current one, and the local setting wins where both exist.

```bash
git config --global user.name "John Doe"
git config --global user.email "john@example.com"
```

To see the resulting settings:

```bash
git config --list
```

Every command documents itself, either way round:

```bash
git <command> --help
git help <command>
```

## Starting a repository

Run this inside the directory that should become the repository:

```bash
git init
```

It creates a subdirectory named `.git` holding everything that makes the directory a repository: the object database, the refs, the configuration, and the commit history. Deleting `.git` deletes the history and leaves an ordinary directory behind, so do not remove it casually.

## Making changes

A file in a Git repository moves through a small set of states, and most confusion about Git comes from losing track of which state a file is in.

![The lifecycle of a file in a git repository, moving between untracked, unmodified, modified and staged, with the transitions labelled by the commands that cause them.|620](../../../assets/git/file-lifecycle.png)

Editing files changes the **working directory**. Those changes are not recorded until they are **staged**, and staged changes are not permanent until they are **committed**. So the loop is: edit, stage with `git add <file>` or `git add <directory>`, then commit.

```bash
git commit -m "<message>"
```

The message matters more than it seems while writing it, since it is the only explanation of the change that survives.

Three shorthands cover most staging:

- `git add -A` stages everything in the working tree: new files, modifications, and deletions.
- `git add .` does the same, but only for the current directory and below.
- `git add -u` stages modifications and deletions of files Git already tracks, and ignores new ones.

:::warning Two shorthands changed meaning in Git 2.0
Older references, including many still online, describe `git add .` as staging new and modified files but **not** deletions. That was true before Git 2.0, which redefined `git add <path>` to mean `git add -A <path>`. Since then `git add .` does stage deletions, and the only difference from `-A` is the path restriction. Relying on the old behaviour silently leaves deletions out of the commit.

The second is `git commit -a`, often described as equivalent to `git add -A` followed by `git commit`. It is not. The `-a` flag stages modifications and deletions of **tracked** files only, so it is equivalent to `git add -u`. New files that Git has never seen are not committed by it, and no warning is given. Combined with a message:

```bash
git commit -am "<message>"
```

this is the fastest way to commit ordinary edits, and the fastest way to forget a file you just created.
:::

To see which files are in which state, and to see the history:

```bash
git status
git log
```

## Working with a remote

A remote repository, on GitHub or elsewhere, serves both as a backup and as the meeting point for collaborators.

The easiest start is to create the repository on the server and clone it, which produces a local repository already linked to the remote:

```bash
git clone https://github.com/LuciferUchiha/georgerowlands.ch.git
```

To attach a remote to a local repository that already exists:

```bash
git remote add origin https://github.com/LuciferUchiha/georgerowlands.ch.git
git branch -M main
git push -u origin main
```

The first line registers the remote under the conventional name `origin`. The second renames the current branch to `main`, matching what most hosts now create by default. The third pushes and, through `-u`, records the remote branch as the upstream of the local one, so later pushes and pulls need no arguments.

To list the remotes:

```bash
git remote -v
```

After that, `git push` sends local commits and `git pull` fetches and integrates others' work. Pull before starting a session, so any commits made from another machine or by a collaborator are already in place.

```bash
git push
git pull
```

## Branching

A branch in Git is a **lightweight movable pointer to a commit**, which is why creating one is instant regardless of repository size. Committing moves the pointer of the current branch forward, and `HEAD` is a further pointer saying which branch is current.

Git's own built-in default branch name is still `master`, configurable with `init.defaultBranch`. Most hosting services and newer setups use `main` instead, which is why the remote instructions above rename it.

Create a branch:

```bash
git branch testing
```

That only creates the pointer. `HEAD` has not moved, so commits still go to the original branch.

![The HEAD pointer still attached to the master branch, which points to the latest commit, with the new testing branch pointing at the same commit.|620](../../../assets/git/head-to-master.png)

Switching moves `HEAD`:

```bash
git checkout testing
```

![HEAD now pointing at the testing branch.|620](../../../assets/git/head-to-testing.png)

Committing after the switch advances `testing` and leaves the other branch where it was, which is the point of branching.

![The testing branch and HEAD advanced by one commit, ahead of the master branch.|620](../../../assets/git/head-ahead.png)

Creating and switching in one step:

```bash
git checkout -b testing
```

:::info checkout is overloaded, switch and restore are not
`git checkout` does two unrelated jobs: moving `HEAD` between branches, and overwriting files in the working directory from some commit. That second job silently discards uncommitted work, which is a sharp edge on a command also used for routine navigation.

Git 2.23 split the two into separate commands, and they are worth preferring:

```bash
git switch testing        # instead of git checkout testing
git switch -c testing     # instead of git checkout -b testing
git restore <file>        # discard working-directory changes to a file
```

`git checkout` still works and is not going away, so older material remains valid.
:::

To list branches, with `-v` for the last commit on each and `--all` to include remote branches:

```bash
git branch
git branch -v
git branch --all
```

## Merging

Merging brings the commits of one branch into another. Take this structure, with two branches based on `master`:

![Two branches, hotfix and iss53, both based on the master branch and both with commits of their own.|620](../../../assets/git/branching.png)

### Fast-forward

When the target branch has no commits of its own since the split, there is nothing to reconcile: the branch being merged already contains the target's history. Git just slides the pointer forward, which is a **fast-forward** merge.

```bash
git checkout master
git merge hotfix
```

![The master branch pointer moved forward onto the hotfix commit, a fast-forward merge that creates no new commit.|620](../../../assets/git/fast-forward.png)

### Three-way

Now delete the merged branch, switch to the other one, and do more work there:

```bash
git branch -d hotfix
git checkout iss53
echo "lots of work" > index.html
git commit -a -m "Did lots of work"
```

![The branch structure before merging iss53 into master, with each branch holding commits the other does not.|760](../../../assets/git/three-way-start.png)

```bash
git checkout master
git merge iss53
```

A fast-forward is impossible here, because `master` has advanced since the split and neither branch contains the other. Git instead performs a **three-way merge**, so named because it uses three commits: the two branch tips and their common ancestor. Comparing each tip against the ancestor tells Git which side changed what, and the result is a new commit with **two parents**. Merge commits are why Git history is not a line but a [[walks-paths-cycles|directed acyclic graph]] of commits.

![The three-way merge result: a new commit with two parents, one on master and one on iss53.|760](../../../assets/git/three-way-end.png)

### Merge conflicts

Occasionally the merge does not go through. If the same part of the same file was changed differently on both branches, Git cannot decide which version is intended and stops, leaving a **merge conflict**. `git status` lists the affected files as `unmerged`.

The conflicting file is rewritten to contain both versions, separated by markers:

```html filename="index.html"
<<<<<<< HEAD:index.html
<div id="footer">contact : email.support@github.com</div>
=======
<div id="footer">
    please contact us at support@github.com
</div>
>>>>>>> iss53:index.html
```

The section above `=======` is the version on the current branch, and the section below it is the version being merged in. Resolving means editing the file into whatever is actually wanted, which may be one side, the other, or a combination, and removing all three marker lines:

```html filename="index.html"
<div id="footer">
    please contact us at email.support@github.com
</div>
```

Then `git add` the resolved file to mark the conflict settled, and commit once every conflict is resolved.
