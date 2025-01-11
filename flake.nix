{
  description = "Personal blog project using python pelican";
  inputs = {
    nixpkgs.url = "github:NixOS/nixpkgs/nixos-24.11";
  };
  outputs = { self, nixpkgs }: let 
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
  in {
    devShells.${system}.default = pkgs.mkShell {
      buildInputs = deps;
      shellHook = ''
        export PELICAN_THEME=${pelican-themes}/Flex
      '';
    };
    packages.${system}.default = let 
      pelican-themes = pkgs.fetchFromGitHub {
        owner = "getpelican";
        repo = "pelican-themes";
        rev = "master";
        sha256 = "sha256-sn+b86zWdo8dko57ayq+Suw2rsW3wLJkx0D3IhfjAfQ=";
      };
    in pkgs.stdenv.mkDerivation {
      name = "michal.parusinski.me";
      # TODO: Gitingore files
      src = ./.;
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
  };
}
