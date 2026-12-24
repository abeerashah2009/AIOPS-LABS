#!/usr/bin/env bash
cd ~/AIOPS-LABS/Lab_10_Defense_in_Depth_Security_Architecture_Threat_Modeling_Segmentation_IAM_PKI_and_Policy_as_Code 2>/dev/null
docker compose down -v 2>/dev/null
docker rm -f stepca keycloak opa falco 2>/dev/null
docker volume rm stepca_data trivy-cache 2>/dev/null
sudo nft delete table inet medledger 2>/dev/null
docker image rm medledger/records-api:1.0 2>/dev/null
exit 0
