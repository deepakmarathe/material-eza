#!/usr/bin/env python3
"""Generate theme.yml (Material Design icons for eza) from Nerd Fonts glyphnames.json.

Every glyph is referenced by its official Nerd Fonts name (md-*) and resolved to a
codepoint from glyphnames.json at generation time — unknown names abort the build,
so a typo can never ship a wrong icon.

Usage: python3 scripts/generate.py [-o theme.yml]
"""
import json
import pathlib
import sys
import urllib.request

GLYPHS_URL = "https://raw.githubusercontent.com/ryanoasis/nerd-fonts/master/glyphnames.json"

# ---------------------------------------------------------------------------
# extension (after last dot, lowercase) -> Material Design Icon name (nf-md-<name>)
# ---------------------------------------------------------------------------
EXTENSIONS = {
    # --- languages ---
    "py": "language_python", "pyi": "language_python", "pyc": "language_python",
    "pyw": "language_python", "whl": "language_python",
    "ipynb": "notebook",
    "js": "language_javascript", "mjs": "language_javascript", "cjs": "language_javascript",
    "ts": "language_typescript", "mts": "language_typescript", "cts": "language_typescript",
    "jsx": "react", "tsx": "react",
    "rb": "language_ruby", "erb": "language_ruby", "gemspec": "language_ruby", "rake": "language_ruby",
    "php": "language_php", "phtml": "language_php",
    "java": "language_java", "jar": "language_java", "class": "language_java",
    "groovy": "language_java",
    "kt": "language_kotlin", "kts": "language_kotlin",
    "swift": "language_swift",
    "c": "language_c", "h": "language_c",
    "cpp": "language_cpp", "cc": "language_cpp", "cxx": "language_cpp",
    "hpp": "language_cpp", "hh": "language_cpp", "hxx": "language_cpp", "mm": "language_cpp",
    "cs": "language_csharp", "csx": "language_csharp", "cshtml": "language_csharp",
    "razor": "language_csharp",
    "go": "language_go",
    "rs": "language_rust",
    "lua": "language_lua",
    "r": "language_r", "rmd": "language_r", "rds": "language_r",
    "hs": "language_haskell", "lhs": "language_haskell",
    "f": "language_fortran", "f90": "language_fortran", "f95": "language_fortran",
    "html": "language_html5", "htm": "language_html5", "xhtml": "language_html5",
    "css": "language_css3", "less": "language_css3",
    "scss": "sass", "sass": "sass",
    "md": "language_markdown", "markdown": "language_markdown", "mdx": "language_markdown",
    "xaml": "language_xaml",
    "coffee": "coffee",
    "ps1": "powershell", "psm1": "powershell", "psd1": "powershell",
    "sh": "bash", "bash": "bash", "zsh": "bash", "fish": "bash",
    "bat": "console", "cmd": "console",
    "asm": "chip", "s": "chip", "ino": "chip", "elf": "chip",
    "hex": "hexadecimal",
    "tex": "math_integral", "bib": "math_integral",
    "graphql": "graphql", "gql": "graphql",
    "sol": "ethereum",
    "vue": "vuejs",
    "nix": "nix",
    "tf": "terraform", "tfvars": "terraform", "hcl": "terraform",
    "bicep": "microsoft_azure",
    "unity": "unity", "prefab": "unity",
    "zig": "flash",
    # --- data / config ---
    "json": "code_json", "jsonc": "code_json", "json5": "code_json", "jsonl": "code_json",
    "xml": "xml", "xsd": "xml", "xsl": "xml", "plist": "xml",
    "yml": "code_braces", "yaml": "code_braces",
    "toml": "cog", "ini": "cog", "cfg": "cog", "conf": "cog", "config": "cog",
    "properties": "cog", "service": "cog",
    "env": "key",
    "csv": "file_delimited", "tsv": "file_delimited",
    "parquet": "table", "avro": "table", "orc": "table",
    "sql": "database", "mysql": "database", "pgsql": "database", "sqlite": "database",
    "sqlite3": "database", "db": "database", "db3": "database", "dat": "database",
    "dump": "database", "pkl": "database", "pickle": "database", "npy": "database",
    "npz": "database",
    "onnx": "brain", "pt": "brain", "pth": "brain", "h5": "brain",
    "safetensors": "brain", "ckpt": "brain",
    "pcap": "lan",
    "http": "api", "rest": "api", "har": "api",
    # --- office / docs ---
    "pdf": "file_pdf_box",
    "doc": "file_word_box", "docx": "file_word_box", "odt": "file_word_box",
    "xls": "file_excel_box", "xlsx": "file_excel_box", "ods": "file_excel_box",
    "ppt": "file_powerpoint_box", "pptx": "file_powerpoint_box", "odp": "file_powerpoint_box",
    "txt": "file_document", "rst": "file_document", "adoc": "file_document",
    "log": "text_box",
    "epub": "book_open_variant", "mobi": "book_open_variant", "azw3": "book_open_variant",
    "ics": "calendar",
    "vcf": "card_account_details",
    "eml": "email", "msg": "email",
    "nfo": "information",
    # --- media ---
    "png": "image", "jpg": "image", "jpeg": "image", "gif": "image", "bmp": "image",
    "webp": "image", "tiff": "image", "tif": "image", "ico": "image", "heic": "image",
    "avif": "image", "psd": "image",
    "svg": "svg",
    "ai": "vector_curve", "eps": "vector_curve",
    "mp3": "music_note", "wav": "music_note", "flac": "music_note", "ogg": "music_note",
    "m4a": "music_note", "aac": "music_note", "opus": "music_note", "mid": "music_note",
    "mp4": "movie", "mkv": "movie", "avi": "movie", "mov": "movie", "webm": "movie",
    "flv": "movie", "wmv": "movie", "m4v": "movie",
    "srt": "subtitles", "vtt": "subtitles",
    "ttf": "format_font", "otf": "format_font", "woff": "format_font",
    "woff2": "format_font", "eot": "format_font",
    "gltf": "cube_outline", "glb": "cube_outline", "obj": "cube_outline",
    "stl": "cube_outline", "fbx": "cube_outline", "blend": "cube_outline",
    "dwg": "drawing", "dxf": "drawing",
    # --- archives / packages / binaries ---
    "zip": "zip_box", "tar": "zip_box", "gz": "zip_box", "bz2": "zip_box",
    "xz": "zip_box", "7z": "zip_box", "rar": "zip_box", "tgz": "zip_box", "zst": "zip_box",
    "iso": "disc",
    "dmg": "apple", "app": "apple", "ipa": "apple",
    "deb": "debian",
    "apk": "android", "aab": "android",
    "exe": "microsoft_windows", "msi": "microsoft_windows", "dll": "microsoft_windows",
    "so": "chip", "dylib": "chip", "o": "chip", "a": "chip", "bin": "chip",
    "wasm": "web",
    # --- security / misc ---
    "pem": "certificate", "crt": "certificate", "cer": "certificate",
    "p12": "certificate", "pfx": "certificate",
    "key": "key", "pub": "key",
    "gpg": "lock", "pgp": "lock", "asc": "lock",
    "sig": "signature",
    "ovpn": "vpn",
    "lock": "lock",
    "torrent": "magnet",
    "bak": "backup_restore", "old": "backup_restore",
    "tmp": "file_clock", "temp": "file_clock", "swp": "file_clock", "swo": "file_clock",
    "diff": "file_compare", "patch": "file_compare",
    "rss": "rss", "atom": "rss",
    "url": "link", "lnk": "link",
    "desktop": "application",
}

# ---------------------------------------------------------------------------
# exact file/directory name -> Material Design Icon name (nf-md-<name>)
# ---------------------------------------------------------------------------
FILENAMES = {
    # --- vcs ---
    ".git": "git", ".gitignore": "git", ".gitattributes": "git", ".gitmodules": "git",
    ".gitconfig": "git", ".gitkeep": "git",
    ".github": "github",
    ".gitlab": "gitlab", ".gitlab-ci.yml": "gitlab",
    # --- meta files ---
    "LICENSE": "scale_balance", "LICENSE.md": "scale_balance", "LICENSE.txt": "scale_balance",
    "COPYING": "scale_balance",
    "README": "book_open_variant", "README.md": "book_open_variant",
    "readme.md": "book_open_variant", "README.txt": "book_open_variant",
    "CHANGELOG": "history", "CHANGELOG.md": "history",
    "CONTRIBUTING.md": "handshake",
    "CODE_OF_CONDUCT.md": "heart",
    "TODO": "format_list_checks", "TODO.md": "format_list_checks",
    # --- build systems ---
    "Makefile": "hammer_wrench", "makefile": "hammer_wrench", "GNUmakefile": "hammer_wrench",
    "CMakeLists.txt": "hammer_wrench", "justfile": "hammer_wrench", "Justfile": "hammer_wrench",
    "build.gradle": "elephant", "settings.gradle": "elephant", "gradlew": "elephant",
    "build.gradle.kts": "elephant", "settings.gradle.kts": "elephant",
    "pom.xml": "language_java",
    # --- containers / infra ---
    "Dockerfile": "docker", "dockerfile": "docker", "Containerfile": "docker",
    "docker-compose.yml": "docker", "docker-compose.yaml": "docker",
    "compose.yml": "docker", "compose.yaml": "docker", ".dockerignore": "docker",
    "Vagrantfile": "cube_outline",
    "flake.lock": "nix",
    "kubernetes": "kubernetes", "k8s": "kubernetes",
    "terraform": "terraform", ".terraform": "terraform",
    "ansible": "ansible",
    "aws": "aws", ".aws": "aws",
    "gcp": "google_cloud", "gcloud": "google_cloud",
    "azure": "microsoft_azure",
    # --- js ecosystem ---
    "package.json": "npm", "package-lock.json": "npm", ".npmrc": "npm", ".npmignore": "npm",
    "node_modules": "npm",
    "yarn.lock": "package_variant", ".yarnrc": "package_variant",
    "pnpm-lock.yaml": "package_variant_closed", "pnpm-workspace.yaml": "package_variant_closed",
    "tsconfig.json": "language_typescript", "jsconfig.json": "language_javascript",
    "vite.config.js": "lightning_bolt", "vite.config.ts": "lightning_bolt",
    "webpack.config.js": "webpack", "webpack.config.ts": "webpack",
    "nuxt.config.js": "nuxt", "nuxt.config.ts": "nuxt",
    "angular.json": "angular",
    "vue.config.js": "vuejs",
    ".prettierrc": "auto_fix", ".prettierrc.json": "auto_fix", ".prettierrc.yml": "auto_fix",
    "firebase.json": "firebase",
    "vercel.json": "triangle",
    # --- language ecosystems ---
    "Cargo.toml": "language_rust", "Cargo.lock": "language_rust",
    "go.mod": "language_go", "go.sum": "language_go",
    "requirements.txt": "language_python", "Pipfile": "language_python",
    "Pipfile.lock": "language_python", "pyproject.toml": "language_python",
    "setup.py": "language_python", "poetry.lock": "language_python", "uv.lock": "language_python",
    "__pycache__": "language_python", "venv": "language_python", ".venv": "language_python",
    "Gemfile": "language_ruby", "Gemfile.lock": "language_ruby", "Rakefile": "language_ruby",
    "composer.json": "language_php", "composer.lock": "language_php",
    # --- dotfiles / shell ---
    ".zshrc": "bash", ".zshenv": "bash", ".zprofile": "bash", ".bashrc": "bash",
    ".bash_profile": "bash", ".profile": "bash", ".vimrc": "console",
    ".editorconfig": "pencil_ruler",
    ".env": "key", ".env.local": "key", ".env.development": "key",
    ".env.production": "key", ".env.example": "key", ".env.test": "key",
    ".vscode": "microsoft_visual_studio_code",
    ".husky": "hook", "hooks": "hook",
    # --- common directories ---
    "src": "folder_pound", "source": "folder_pound", "lib": "folder_pound",
    "dist": "folder_cog", "build": "folder_cog", "out": "folder_cog",
    "target": "folder_cog", "output": "folder_cog", "bin": "folder_cog",
    "config": "folder_cog", "conf": "folder_cog", "settings": "folder_cog",
    ".config": "folder_cog",
    "test": "test_tube", "tests": "test_tube", "__tests__": "test_tube",
    "spec": "test_tube", "cypress": "test_tube", "e2e": "test_tube",
    "docs": "folder_text", "doc": "folder_text",
    "assets": "folder_image", "static": "folder_image",
    "public": "folder_network", "www": "folder_network",
    "images": "folder_multiple_image", "img": "folder_multiple_image",
    "icons": "folder_multiple_image", "media": "folder_multiple_image",
    "pictures": "folder_multiple_image", "photos": "folder_multiple_image",
    "fonts": "format_font",
    "scripts": "folder_play",
    "vendor": "folder_multiple", "third_party": "folder_multiple", "external": "folder_multiple",
    "secrets": "folder_key", "private": "folder_key", "keys": "folder_key",
    "locales": "earth", "i18n": "earth", "lang": "earth", "translations": "earth",
    "logs": "folder_text",
    "tmp": "folder_clock", "temp": "folder_clock", "cache": "folder_clock",
    ".cache": "folder_clock",
    "downloads": "folder_download",
    "music": "folder_music", "audio": "folder_music",
    "videos": "folder_play", "movies": "folder_play",
    "components": "puzzle",
    "utils": "folder_wrench", "helpers": "folder_wrench", "shared": "folder_wrench",
    "common": "folder_wrench",
    "api": "api", "routes": "routes",
    "store": "store", "stores": "store",
    "styles": "palette", "themes": "palette", "css": "palette",
    "types": "shape", "typings": "shape", "@types": "shape", "interfaces": "shape",
    "data": "database", "database": "database", "migrations": "database_sync",
    "models": "cube_outline",
    "coverage": "shield_check", "security": "shield_lock",
    "examples": "presentation", "samples": "presentation", "demo": "presentation",
    "workflows": "robot", "ci": "robot",
    "android": "android", "ios": "apple", "macos": "apple",
    "windows": "microsoft_windows", "linux": "linux",
    "packages": "package_variant",
    "plugins": "power_plug", "extensions": "power_plug", "addons": "power_plug",
    "notebooks": "notebook",
    "docker": "docker", "graphql": "graphql", "prisma": "database",
    # --- macOS / home dirs ---
    "Desktop": "monitor", "Documents": "folder_text", "Downloads": "folder_download",
    "Music": "folder_music", "Pictures": "folder_multiple_image", "Movies": "folder_play",
    "Library": "library", "Applications": "apps",
}


def main() -> None:
    out_path = pathlib.Path(sys.argv[sys.argv.index("-o") + 1]) if "-o" in sys.argv \
        else pathlib.Path(__file__).resolve().parent.parent / "theme.yml"
    cache = pathlib.Path(__file__).resolve().parent / "glyphnames.json"
    if not cache.exists():
        print(f"downloading {GLYPHS_URL}", file=sys.stderr)
        urllib.request.urlretrieve(GLYPHS_URL, cache)
    glyphs = json.loads(cache.read_text())

    wanted = set(EXTENSIONS.values()) | set(FILENAMES.values())
    unknown = sorted(n for n in wanted if f"md-{n}" not in glyphs)
    if unknown:
        sys.exit("FATAL: glyph names not in Nerd Fonts md- set:\n  " + "\n  ".join(unknown))

    def entry(key: str, name: str) -> str:
        g = glyphs[f"md-{name}"]
        k = f'"{key}"' if key.startswith("@") or " " in key else key
        return f'  {k}: {{icon: {{glyph: "{g["char"]}"}}}}  # nf-md-{name} U+{g["code"].upper()}'

    lines = [
        "# material-eza — Material Design icon theme for eza",
        "# GENERATED by scripts/generate.py — do not edit by hand; edit the tables there.",
        "# Glyphs: Material Design Icons (Apache-2.0) via Nerd Fonts (MIT).",
        "",
        "extensions:",
        *(entry(k, v) for k, v in sorted(EXTENSIONS.items())),
        "",
        "filenames:",
        *(entry(k, v) for k, v in sorted(FILENAMES.items())),
        "",
    ]
    out_path.write_text("\n".join(lines))
    print(f"wrote {out_path}: {len(EXTENSIONS)} extensions, {len(FILENAMES)} filenames")


if __name__ == "__main__":
    main()
