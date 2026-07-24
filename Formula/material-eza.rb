# Homebrew formula. Tap usage:
#   brew tap deepakmarathe/material-eza https://github.com/deepakmarathe/material-eza
#   brew install --HEAD deepakmarathe/material-eza/material-eza
# (For versioned installs, cut a GitHub release and fill in url/sha256.)
class MaterialEza < Formula
  desc "Material Design icon theme for eza (ls) with one-command setup"
  homepage "https://github.com/deepakmarathe/material-eza"
  head "https://github.com/deepakmarathe/material-eza.git", branch: "main"
  license "MIT"

  depends_on "eza"

  def install
    pkgshare.install "theme.yml"
    bin.install "install.sh" => "material-eza"
  end

  def caveats
    <<~EOS
      Run the setup (installs the theme, a Nerd Font, and zsh aliases):
        material-eza
      Then set your terminal font to a Nerd Font, e.g. "JetBrainsMono Nerd Font".
    EOS
  end

  test do
    assert_path_exists pkgshare/"theme.yml"
  end
end
