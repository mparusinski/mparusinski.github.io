# Setting up virtual environment

Requires Python 2.7

```sh
pip install virtualenv
virtualenv -p /usr/bin/python .
source ./bin/activate
pip install -r requirements.txt
```

# Running Pelican server

## Windows

```batch
cd output
python -m pelican.server
cd ..
```