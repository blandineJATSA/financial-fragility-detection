# Dashboard

Application Streamlit à **2 pages**, lisant la table `fct_client_risk_scores` dans BigQuery.
Une ligne de données = un client sur un mois.

## Page 1 : Vue globale

![Vue globale](assets/dashboard_vue_globale.png)

| Indicateur | Période | Définition |
|---|---|---|
| Clients suivis | Tous les mois | Nombre de clients distincts. |
| Clients signalés par le modèle | Dernier mois | Clients que le modèle repère comme susceptibles de devenir fragiles dans les 3 mois. |
| Clients déjà en fragilité légale | Dernier mois | Clients qui remplissent déjà les critères légaux. Le cumul sur tous les mois est en info-bulle. |
| Part de clients à risque à 3 mois (cible) | Tous les mois | Part des lignes client × mois où le client devient fragile dans les 3 mois suivants. Ce n'est pas le recall du modèle. |

Graphiques :
- évolution mensuelle des clients signalés par le modèle et des clients en fragilité légale ;
- répartition des clients par niveau de vigilance (faible, modéré, élevé, critique), au dernier mois ;
- tableau filtrable des clients à vigilance élevée ou critique.

## Page 2 : Profil client

![Profil client](assets/dashboard_profil_client.png)

- sélecteur de client ;
- niveau de vigilance et score sur 100 ;
- recommandation associée au niveau ;
- évolution du solde de fin de mois, ligne en pointillé à 0 € ;
- indicateurs du dernier mois avec variation par rapport au mois précédent : incidents de paiement, découverts, part des revenus consacrée aux charges.

## Limites actuelles

- L'explicabilité SHAP par client n'est pas affichée dans le dashboard ; elle est produite dans le notebook de modélisation (`notebooks/02_modeling.ipynb`) et décrite dans la [model card](04_model_card.md).
- Les données sont synthétiques.
- Le score est une aide à l'analyse destinée à un conseiller, pas une décision automatisée.
