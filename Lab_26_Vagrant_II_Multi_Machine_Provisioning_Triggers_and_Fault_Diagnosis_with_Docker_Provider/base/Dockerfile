FROM ubuntu:24.04

ARG UID=1000
ARG GID=1000
ENV DEBIAN_FRONTEND=noninteractive

RUN apt-get update \
 && apt-get install -y --no-install-recommends \
      openssh-server sudo python3 python3-apt ca-certificates \
      iproute2 iputils-ping curl procps less \
 && rm -rf /var/lib/apt/lists/*

RUN userdel -r ubuntu \
 && groupadd -g "${GID}" vagrant \
 && useradd -m -u "${UID}" -g "${GID}" -s /bin/bash vagrant \
 && echo 'vagrant ALL=(ALL) NOPASSWD:ALL' > /etc/sudoers.d/vagrant \
 && chmod 0440 /etc/sudoers.d/vagrant

COPY vagrant_lab_key.pub /home/vagrant/.ssh/authorized_keys

RUN chmod 700 /home/vagrant/.ssh \
 && chmod 600 /home/vagrant/.ssh/authorized_keys \
 && chown -R vagrant:vagrant /home/vagrant/.ssh \
 && sed -i 's/^#\?PasswordAuthentication.*/PasswordAuthentication no/' /etc/ssh/sshd_config \
 && mkdir -p /run/sshd \
 && rm -f /etc/ssh/ssh_host_*

EXPOSE 22

CMD ["/bin/sh", "-c", "ssh-keygen -A && exec /usr/sbin/sshd -D -e"]
