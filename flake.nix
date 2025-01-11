{
  description = "Personal blog project using python pelican";
  inputs = {
    nixpkgs.url = "github:NixOS/nixpkgs/nixos-24.11";
  };
  outputs = { self, nixpkgs }: {
    devShell.x86_64-linux = let 
      system = "x86_64-linux";
      pkgs = import nixpkgs { inherit system; };
    in pkgs.mkShell {
      buildInputs = with pkgs; [
        (python3.withPackages (ps: [ ps.pelican ps.markdown ]))
      ];
    }; 
  };
}
