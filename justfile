build:
  podman rmi -f localhost/rpm-dev:1
  podman build --squash -t localhost/rpm-dev:1 .
  toolbox create --image localhost/rpm-dev:1 rpm-dev
enter:
  toolbox run -c rpm-dev sudo dnf update -y
  toolbox enter rpm-dev

