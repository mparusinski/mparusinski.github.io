# Setting up virtual environment

Make sure you have Git LFS installed

```sh
sudo apt install git-lfs
git lfs install
git lfs fetch
```

Requires Python 2.7

```sh
pip install virtualenv
virtualenv -p /usr/bin/python .
source ./bin/activate
pip install -r requirements.txt
```

Themes need to be installed:

```sh
mkdir -p ~/Development
pushd ~/Development
git clone --recursive https://github.com/getpelican/pelican-themes
popd
```

# Running Pelican server

## Linux

```sh
./develop_server.sh start 8080
```

## Windows

```batch
cd output
python -m pelican.server
cd ..
```

# Updating the pages

```sh
cd output
git checkout master
git pull origin master
# ADD stuff
git commit -m "Commit name"
git push origin master
cd ../
```

# References

1. [https://rsip22.github.io/blog/create-a-blog-with-pelican-and-github-pages.html](https://rsip22.github.io/blog/create-a-blog-with-pelican-and-github-pages.html)