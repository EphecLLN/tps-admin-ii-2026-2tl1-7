FROM internetsystemsconsortium/bind9:9.18

# Copier les fichiers de configuration
COPY config/named.conf /etc/bind/named.conf
COPY zones/l1-7.ephec-ti.be.zone /etc/bind/l1-7.ephec-ti.be.zone

# S'assurer que bind peut écrire (pour DNSSEC)
RUN chown -R bind:bind /etc/bind/

# On utilise l'ENTRYPOINT de l'image de base
# On ajoute nos arguments via CMD pour :
# -g : mode foreground (pour les logs)
# -c : fichier de config personnalisé
CMD ["-g", "-c", "/etc/bind/named.conf"]
