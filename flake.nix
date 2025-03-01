{
  description = "Personal blog project using python pelican";
  inputs = {
    nixpkgs.url = "github:NixOS/nixpkgs/nixos-24.11";
    gitignore = {
      url = "github:hercules-ci/gitignore.nix";
      inputs.nixpkgs.follows = "nixpkgs";
    };
    pre-commit-hooks = {
      url = "github:cachix/git-hooks.nix";
      inputs.nixpkgs.follows = "nixpkgs";
    };
  };
  outputs = { self, nixpkgs, gitignore, pre-commit-hooks }:
    let
      system = "x86_64-linux";
      pkgs = import nixpkgs { inherit system; };
      # Note: fetchFromGitHub doesn't do submodules
      #       we fetch the theme directly
      pelican-flex-theme = pkgs.fetchFromGitHub {
        owner = "alexandrevicenzi";
        repo = "Flex";
        rev = "master";
        sha256 = "sha256-I/WEqFMZbnJvX4NMeqB+o9LzD4im1BwOwgaqqDqbL2s=";
      };
      deps = with pkgs; [
        pelican-flex-theme
        (python3.withPackages (ps: [ ps.pelican ps.markdown ]))
      ];
      inherit (gitignore.lib) gitignoreSource;
      static-website = pkgs.stdenv.mkDerivation {
        name = "blog";
        src = gitignoreSource ./.;
        version = "0.1.2";
        nativeBuildInputs = deps;
        buildPhase = ''
          rm -rf output/*
          PELICAN_THEME=${pelican-flex-theme} pelican content -o output -s pelicanconf.py
        '';
        installPhase = ''
          mkdir -p $out
          cp -r output/* $out 
        '';
      };
      checks = {
        pre-commit-check = pre-commit-hooks.lib.${system}.run {
          src = ./.;
          hooks = {
            nixpkgs-fmt.enable = true;
            pylint.enable = true;
            markdownlint.enable = true;
          };
        };
      };
    in
    {
      devShells.${system}.default =
        let
          shellHook = ''
            export PELICAN_THEME=${pelican-flex-theme}
          '';
        in
        pkgs.mkShell {
          buildInputs = deps;
          inherit (checks.pre-commit-check) shellHook;
        };
      packages.${system}.default = static-website;
      apps.${system}.default =
        let
          serv = pkgs.writeShellApplication {
            name = "serve";
            runtimeInputs = [ static-website ] ++ deps;
            text = ''
              ls -d ${static-website}
              pelican --relative-urls -p 8080 -l ${static-website}
            '';
          };
        in
        {
          type = "app";
          program = "${serv}/bin/serve";
        };
    };
}
