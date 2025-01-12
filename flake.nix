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
    inherit (gitignore.lib) gitignoreSource;
    static-website = pkgs.stdenv.mkDerivation {
      name = "blog";
      src = gitignoreSource ./.;
      nativeBuildInputs = deps;
      buildPhase = ''
        export PELICAN_THEME=${pelican-themes}/Flex
        pelican content -o output -s pelicanconf.py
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
        export PELICAN_THEME=${pelican-themes}/Flex
      '';
    };
    packages.${system}.default = static-website;
    apps.${system}.default = let 
      serv = pkgs.writeShellApplication {
        name = "serve";
        runtimeInputs = [ static-website ] ++ deps;
        text = ''
          pelican --relative-urls -p 8080 -l ${static-website}/
        '';
      };
    in {
      type = "app";
      program = "${serv}/bin/serve";
    };
  };
}
