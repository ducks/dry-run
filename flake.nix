{
  description = "Dry Run — a Zola comedy collection";
  inputs.nixpkgs.url = "github:NixOS/nixpkgs/nixos-unstable";
  outputs = { self, nixpkgs }:
    let
      systems = [ "x86_64-linux" "aarch64-linux" "x86_64-darwin" "aarch64-darwin" ];
      eachSystem = f: nixpkgs.lib.genAttrs systems (system: f (import nixpkgs { inherit system; }));
    in {
      packages = eachSystem (pkgs: {
        default = assert pkgs.zola.version == "0.23.6"; pkgs.stdenvNoCC.mkDerivation {
          pname = "dry-run";
          version = "0.1.0";
          src = pkgs.lib.cleanSource ./.;
          nativeBuildInputs = [ pkgs.zola pkgs.python3 pkgs.gnumake ];
          SSL_CERT_FILE = "${pkgs.cacert}/etc/ssl/certs/ca-bundle.crt";
          buildPhase = "make build";
          doCheck = true;
          checkPhase = "make test && python3 scripts/check-site.py";
          installPhase = "cp -r public $out";
        };
      });
      devShells = eachSystem (pkgs: {
        default = pkgs.mkShell { packages = [ pkgs.zola pkgs.python3 pkgs.gnumake ]; };
      });
      checks = eachSystem (pkgs: { site = self.packages.${pkgs.stdenv.hostPlatform.system}.default; });
    };
}
