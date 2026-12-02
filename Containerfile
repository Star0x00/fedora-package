# vim: set filetype=dockerfile

FROM registry.fedoraproject.org/fedora-toolbox:45
RUN dnf config-manager setopt \
    fedora.baseurl='https://mirrors.ustc.edu.cn/fedora/releases/$releasever/Everything/$basearch/os/' \
    fedora.metalink= \
    updates.baseurl='https://mirrors.ustc.edu.cn/fedora/updates/$releasever/Everything/$basearch/' \
    updates.metalink=
RUN dnf copr enable aldantanneo/jj-vcs -y --quiet
RUN dnf --assumeyes --quiet install copr-cli copr neovim jj-cli git ripgrep fd
RUN dnf clean all
