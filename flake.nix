{
  description = "Personal blog project using python pelican";
  inputs = {
    nixpkgs.url = "github:NixOS/nixpkgs/nixos-24.11";
    gitignore = {
      url = "github:hercules-ci/gitignore.nix";
      inputs.nixpkgs.follows = "nixpkgs";
    };
  };
  outputs = { self, nixpkgs, gitignore }: let 
    system = "x86_64-linux";
    pkgs = import nixpkgs { inherit system; };
    # Note: fetchFromGitHub doesn't do submodules
    #       we fetch the theme directly
    pelican-flex-theme = pkgs.fetchFromGitHub {
      owner = "alexandrevicenzi";
      repo = "Flex";
      rev = "master";
      sha256 = "sha256-s11jku4KYOPbxym+/MZvfHlPO6xBHsiLHu3YA0p7Z4A=";
    };
    deps = with pkgs; [
      pelican-flex-theme
      (python3.withPackages (ps: [ ps.pelican ps.markdown ]))
      (aspellWithDicts (dicts: with dicts; [
        en
        en-computers
      ]))
    ];
    inherit (gitignore.lib) gitignoreSource;
    static-website = pkgs.stdenv.mkDerivation {
      name = "blog";
      src = gitignoreSource ./.;
      version = "0.1.1";
      nativeBuildInputs = deps;
      buildPhase = ''
        PELICAN_THEME=${pelican-flex-theme} pelican content -o output -s pelicanconf.py
      '';
      installPhase = ''
        mkdir -p $out
        cp -r output/* $out 
      '';
    };
  in {
    devShells.${system}.default = pkgs.mkShell {
      buildInputs = deps;
      shellHook = ''
        export PELICAN_THEME=${pelican-flex-theme}
      '';
    };
    packages.${system}.default = static-website;
    apps.${system}.default = let 
      serv = pkgs.writeShellApplication {
        name = "serve";
        runtimeInputs = [ static-website ] ++ deps;
        text = ''
          ls -d ${static-website}
          pelican --relative-urls -p 8080 -l ${static-website}
        '';
      };
    in {
      type = "app";
      program = "${serv}/bin/serve";
    };
  };
}
