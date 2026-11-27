{
  description = "Personal blog project using pelican";
  inputs = {
    nixpkgs.url = "github:NixOS/nixpkgs/nixos-unstable";

    git-hooks = {
      url = "github:cachix/git-hooks.nix";
      inputs.nixpkgs.follows = "nixpkgs";
    };

    # Pelican theme. Use my own fork later, change only this URL
    flex-theme = {
      url = "github:alexandrevicenzi/Flex";
      flake = false;
    };
  };
  outputs = { self, nixpkgs, git-hooks, flex-theme }:
    let
      systems = [
        "x86_64-linux"
        "aarch64-linux"
        "x86_64-darwin"
        "aarch64-darwin"
      ];

      forAllSystems = f:
        nixpkgs.lib.genAttrs systems (system: f nixpkgs.legacyPackages.${system});

      # Python environment with Pelican and common extras.
      pythonEnv = pkgs:
        pkgs.python3.withPackages (ps: with ps; [
          pelican
          markdown
          typogrify
          ghp-import
        ]);

      # Alt-text checker for images in content files (stdlib-only Python,
      # see tools/check_alt_text.py).
      checkAltText =
        pkgs:
        pkgs.writeShellScriptBin "check-alt-text" ''
          exec ${pkgs.python3}/bin/python3 ${./tools/check_alt_text.py} "$@"
        '';

      # Modified-date checker for content files (stdlib-only Python,
      # see tools/check_modified.py).
      checkModified =
        pkgs:
        pkgs.writeShellScriptBin "check-modified" ''
          exec ${pkgs.python3}/bin/python3 ${./tools/check_modified.py} "$@"
        '';

      # Git hooks (installed automatically by `nix develop`).
      preCommit = pkgs:
        git-hooks.lib.${pkgs.stdenv.hostPlatform.system}.run {
          src = ./.;

          # Generated or vendored files that hooks should never touch.
          excludes = [
            "^output/"
            "^cache/"
            "^result"
            "flake\\.lock$"
          ];

          hooks = {
            # Conventional commits, checked on `git commit` (commit-msg stage).
            commitizen.enable = true;

            # Nix
            nixpkgs-fmt.enable = true;

            # Python (pelicanconf.py, publishconf.py, tasks.py, plugins)
            ruff.enable = true;
            ruff-format.enable = true;

            # CSS / JS / config files (e.g. custom theme overrides, CI workflows)
            prettier = {
              enable = true;
              types_or = [ "css" "javascript" "json" "yaml" ];
            };

            # Generate hygiene, safe for Markdown content
            end-of-file-fixer.enable = true;
            trim-trailing-whitespace.enable = true;
            check-yaml.enable = true;
            check-added-large-files.enable = true;

            # Detect typos
            typos = {
              enable = true;
              files = "^content/";
            };

            # Images in Markdown articles must have alt text.
            # Enable only markdownlint rule MD045 (accessibility):
            # "default = false" keeps the human-written prose untouched.
            markdownlint = {
              enable = true;
              files = "^content/.*\\.md$";
              settings.configuration = {
                default = false;
                MD045 = true;
              };
            };

            # Images in Markdown/RST content must have alt text: raw HTML
            # <img> tags and RST .. image:: / .. figure:: directives.
            "check-alt-text" = {
              enable = true;
              name = "check-alt-text";
              description = "Check that images in content files have alt text";
              package = checkAltText pkgs;
              entry = "${checkAltText pkgs}/bin/check-alt-text";
              files = "^content/.*\\.(md|rst)$";
            };
            # Modified articles/pages must bump their Modified/:modified:
            # date in the same commit.
            "check-modified" = {
              enable = true;
              name = "check-modified";
              description = "Check that modified content files bump the Modified date";
              package = checkModified pkgs;
              entry = "${checkModified pkgs}/bin/check-modified";
              files = "^content/.*\\.(md|rst)$";
            };
          };
        };
    in
    {
      # `nix flake check` runs every hook against the whole repo (useful in CI)
      checks = forAllSystems (pkgs: {
        pre-commit-check = preCommit pkgs;
      });

      # `nix build` -> ./result contains the built site (uses publishconf.py
      packages = forAllSystems (pkgs: {
        default = pkgs.stdenvNoCC.mkDerivation {
          pname = "michal-parusinski-me";
          version = "0.1.0";
          src = self;

          nativeBuildInputs = [ (pythonEnv pkgs) ];

          buildPhase = ''
            runHook preBuild
            export PELICAN_THEME=${flex-theme}
            pelican content -s publishconf.py -o output
            runHook postBuild
          '';

          installPhase = ''
            runHook preInstall
            cp -r output $out
            runHook postInstall
          '';
        };
      });

      # `nix run` -> live-reloading dev server on http://localhost:8000
      apps = forAllSystems (pkgs: {
        default = {
          type = "app";
          program = "${pkgs.writeShellApplication {
            name = "pelican-serve";
            runtimeInputs = [ (pythonEnv pkgs) ];
            text = ''
              export PELICAN_THEME=${flex-theme}
              pelican --autoreload --listen --bind 127.0.0.1 --port 8000 \
                content -s pelicanconf.py -o output
            '';
          }}/bin/pelican-serve";
        };
      });

      # `nix develop` -> shell with pelican, markdown, etc.
      devShells = forAllSystems (pkgs:
        let
          hooks = preCommit pkgs;
        in
        {
          default = pkgs.mkShell {
            packages = [
              (pythonEnv pkgs)
              pkgs.git
              # aspell + English dictionary (the `en` dict also serves the
              # en-gb variant) for ./spell_check.sh — run it inside
              # `nix develop` so aspell is on PATH.
              (pkgs.aspellWithDicts (d: [ d.en ]))
            ] ++ hooks.enabledPackages;

            shellHook = ''
              ${hooks.shellHook}
              export PELICAN_THEME=${flex-theme}
              echo "Pelican dev shell - try: pelican --autoreload --listen"
            '';
          };
        });

      formatter = forAllSystems (pkgs: pkgs.nixpkgs-fmt);
    };
}
