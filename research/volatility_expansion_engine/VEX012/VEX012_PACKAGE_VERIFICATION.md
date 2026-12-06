# VEX-012 — VÉRIFICATION DU PAQUET DE RE-TEST (avant envoi)
Archive : VEX010/livraison_parite/VEX010_test_parite_MT5.zip, régénérée
au commit 3ce3d25e (VEX-011). Contenu vérifié par lecture du zip :
- VexParityTest.mq5, VexEngine.mqh, VexConfig.mqh, VexMeasures.mqh,
  VexStateMachine.mqh, VEX_Measure.mq5, vex_vectors_input.csv
  (1 728 barres), PROCEDURE_PARITE.md.
- Correction VEX-011 présente dans le VexEngine.mqh DE L'ARCHIVE :
  « age_at_check » (3 occurrences : capture avant étape, condition
  d'expiration, condition de maturité) ; l'ancien incrément en fin
  de barre a été retiré.
- Tous les fichiers sont suivis par Git au même commit.
État : paquet vérifié et livré ; EN ATTENTE du nouveau fichier
vex_vectors_output.csv de l'utilisateur. Comparaison prévue :
1 728 timestamps/états, 12 détections (entrées TRANSITION),
8 événements (entrées EXPANSION), 4 détections non confirmées,
conditions d'expiration et de maturité aux barres exactes.
Verdict selon mesure : VALIDATED si 1 728/1 728, sinon
WITH_LIMITATIONS ou FAILED. Aucune modification du Python ni des seuils.
