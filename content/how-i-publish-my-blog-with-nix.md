Title: Publishing a pelican blog using nix
Date: 2025-01-11 09:00
Category: Nix
Tags: pelican, nix
Slug: publish-blog-using-nix
Authors: Michal Parusinski
Summary: How I use nix with pelican to publish this blog
Status: draft

This website is statically generated using [pelican](https://getpelican.com/) and using [nix flakes](https://nixos.wiki/wiki/Flakes). Here is how it is done.

# Overview

I use pelican to publish this blog. Pelican is a 
python based command line tool to generate a static 
website. Pelican requires writing the articles in
reStructuredText or Markdown and placing this files
in a folder which I call `content`. To generate
the website I simply run a command

```bash
pelican -r content -o output -s pelicanconf.py
```

I spare the details on how to install pelican. In the 
above command I specify the source folder `content`,
the `output` destination folder and finally a 
configuration file called `pelicanconf.py` that 
contain various website information like the
name of website, the locale or the theming.

I will explain how I use Nix flakes to manage
dependencies, build the website, run it locally
and how I publish it.

# Creating a development environment (nix-shell)

The purpose of a nix shell is to have a shell 
environment where all the tooling is installed
and one can develop various helper scripts (e.g. 
script to run the website locally).

First I create the `flake.nix` file:

```nix
{
    description = "Simple blog project";
    inputs = {
        nixpkgs.url = "github:NixOS/nixpkgs/nixos-24.11";
    }
    outputs = { self, nixpkgs }: let
        system = "x86_64-linux";
        pkgs = import nixpkgs { inherit system; }
        deps = with pkgs; [
            (python3.withPackages (ps: [ ps.pelican ps.markdown ]))
        ];
    in {
        devShells.${system} = pkgs.mkShell {
            buildInputs = deps;
        };
    };
}
```

Basically this tells how to make a shell environment
with pelican installed and markdown support. It can
be invoked like this:

```shell
nix develop
pelican -r ./content -o ./dev-output -s pelicanconf.py
```

Now this may not work. Well it does not work for me
because I use a theme from 
[pelican-themes](https://pelicanthemes.com/). This
is an external dependency.

Nix flakes support external dependencies. In this case
pelican themes is not a nix flake project (does not
have a `flake.nix`) so we need to turn into a nix
derivation *from scratch*. This can be done
using `fetchFromGitHub`:

```nix
{
    description = "Simple blog project";
    inputs = {
        nixpkgs.url = "github:NixOS/nixpkgs/nixos-24.11";
    }
    outputs = { self, nixpkgs }: let
        system = "x86_64-linux";
        pkgs = import nixpkgs { inherit system; }
        pelican-themes = pkgs.fetchFromGitHub {
            owner = "getpelican";
            repo = "pelican-themes";
            rev = "master";
            sha256 = "sha256-sn+b86zWdo8dko57ayq+Suw2rsW3wLJkx0D3IhfjAfQ=";
        };
        deps = with pkgs; [
            pelican-themes
            (python3.withPackages (ps: [ ps.pelican ps.markdown ]))
        ];
    in {
        devShells.${system} = pkgs.mkShell {
            buildInputs = deps;
            shellHook = ''
              export PELICAN_THEME=${pelican-themes}/Flex
            '';
        };
    };
}
```

Now after running `nix develop` I can access the 
path to the *Flex* theme via the environment
variable **PELICAN_THEME** (which happen to be
what I use in `pelicanconf.py`).



