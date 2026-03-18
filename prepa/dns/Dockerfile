FROM internetsystemsconsortium/bind9:9.18

COPY named.conf /etc/bind/named.conf
COPY l1-7.ephec-ti.be.zone /etc/bind/l1-7.ephec-ti.be.zone

RUN chown -R bind:bind /etc/bind

EXPOSE 53/udp 53/tcp

CMD ["/usr/sbin/named","-g","-c","/etc/bind/named.conf","-u","bind"]

