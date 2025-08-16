# Prerequisites

Make sure you have Git LFS installed

```bash
sudo pacman -S git-lfs
git lfs install
git lfs fetch
```

Clone the project

```bash
git clone --recursive git@github.com:mparusinski/mparusinski.github.io-src.git
```

# Run locally

Requires Python 3 (last tested on python 3.13)

```bash
sudo pacman -S python
```

To setup up the virtual environment if not done already

```bash
virtualenv venv
pip install -r requirements.txt
```

Activate the virtual environment

```bash
source venv/bin/activate
```

Themes need to be installed:

```bash
mkdir -p ~/dev
pushd ~/dev
git clone --recursive https://github.com/getpelican/pelican-themes
popd
```

# Running Pelican server

```sh
./develop_server.sh start 8080
```

# Updating the pages

```sh
./publish.sh
```

# References

1. [https://rsip22.github.io/blog/create-a-blog-with-pelican-and-github-pages.html](https://rsip22.github.io/blog/create-a-blog-with-pelican-and-github-pages.html)
