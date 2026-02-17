{ pkgs ? import <nixpkgs> {} }:

pkgs.mkShell {
  buildInputs = with pkgs; [
    python3
    python3Packages.textual
    python3Packages.icalendar
    python3Packages.python-dateutil
    python3Packages.click
    python3Packages.pytest
    python3Packages.pytest-asyncio
  ];

  shellHook = ''
    echo "JAS Development Environment"
    echo "==========================="
    echo ""
    echo "Available commands:"
    echo "  python3 -m jas init          # Initialize JAS"
    echo "  python3 -m jas run           # Launch TUI"
    echo "  python3 -m jas --help        # Show all commands"
    echo "  python3 create_demo_data.py  # Load demo data"
    echo ""
    echo "Python packages loaded:"
    echo "  ✓ textual (TUI framework)"
    echo "  ✓ icalendar (calendar integration)"
    echo "  ✓ click (CLI framework)"
    echo "  ✓ pytest (testing)"
    echo ""
  '';
}
