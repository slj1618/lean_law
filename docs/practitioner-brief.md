# Relecture de la paie camerounaise 2026 / Review of Cameroonian payroll 2026

*Projet libre (CC0) : chaque règle de paie est codée depuis les textes officiels et vérifiée par ordinateur pour tous
les salaires. Nous cherchons un expert-comptable ou conseil fiscal pour relire. / An open-source (CC0) project: each
payroll rule is encoded from the official texts and machine-checked for every salary. We are looking for a chartered
accountant or tax adviser to review it.*

## Français

**Ce qui est fait.** IRPP (art. 29, 34, 69 CGI), CAC (art. 71), pension CNPS (décret 2016/072), Crédit Foncier, RAV
et TDL (art. C 86) sont codés deux fois : une fois depuis l'édition française, une fois depuis l'édition anglaise.
Chaque valeur renvoie à une citation et à une page. Un assistant de preuve (Lean 4) démontre les résultats ci-dessous
pour **tout** salaire mensuel, et pas seulement sur des exemples.

**Constats** (salaire brut mensuel) :
1. Le barème IRPP de la DGI (DSSI) suit la loi jusqu'à 750 000 F. Au-delà, il retient moins : 3 675 F de moins à
   1 000 000 F et 85 225 F de moins à 2 000 000 F. Il plafonne la déduction CNPS à 75 000 F au lieu de 31 500 F, et
   n'applique pas le plafond de 4 800 000 F de frais professionnels.
2. La note explicative imprimée dans le CGI 2026 applique encore 2,8 % plafonné à 300 000 F, les taux du décret
   abrogé en 2016. Elle sur-retient jusqu'à 8 023 F par mois (à 750 000 F).
3. Seize tranches de salaire où une augmentation fait baisser le net, par exemple de 500 001 à 502 020 F. Elles sont
   dues aux montants forfaitaires de la RAV et de la TDL, et la preuve montre qu'il n'y en a pas d'autres.
4. Pour la paie, les deux éditions concordent. Ailleurs dans le CGI, elles divergent (taxe environnementale).

**Ce que nous vous demandons** (environ 2 à 3 heures) :
- relire les neuf fiches de règles (une page chacune, avec citations) ;
- nous dire, à votre connaissance :
  - quel texte les employeurs appliquent quand la loi, la note et le barème divergent, et lequel prévaut en contrôle ;
  - s'il existe une instruction qui explique le plafond de 75 000 F du barème ;
  - quelle assiette est retenue pour le Crédit Foncier (le texte renvoie à la « taxe proportionnelle »), et si
    l'arrondi au millier est appliqué ;
  - si la TDL est calculée sur le salaire de base ou sur le brut ;
  - si 4,2 % / 750 000 F reste le taux CNPS en vigueur.

Votre nom figurera dans le projet si vous le souhaitez. Conditions : [à convenir]. Ceci n'est pas un conseil fiscal ;
le but est de rendre ces règles vérifiables par tous.

## English

**What is done.** IRPP (CGI arts. 29, 34, 69), CAC (art. 71), the CNPS pension (decree 2016/072), Crédit Foncier, RAV
and TDL (art. C 86) are each encoded twice: once from the French edition and once from the English edition. Every
value points to a quotation and a page. A proof assistant (Lean 4) proves the results below for **every** monthly
salary, not just for samples.

**Findings** (gross monthly salary):
1. The DGI's IRPP schedule (DSSI) follows the statute up to 750 000 F. Above that it withholds less: 3 675 F less at
   1 000 000 F and 85 225 F less at 2 000 000 F. It caps the CNPS deduction at 75 000 F instead of 31 500 F, and does
   not apply the 4 800 000 F cap on professional expenses.
2. The explanatory note printed in the 2026 CGI still applies 2.8 % capped at 300 000 F, the rates of the decree
   repealed in 2016. It over-withholds by up to 8 023 F a month (at 750 000 F).
3. Sixteen salary ranges where a raise lowers take-home pay, e.g. from 500 001 to 502 020 F. They come from the flat
   amounts of RAV and TDL, and the proof shows there are no others.
4. For payroll the two editions agree. Elsewhere in the CGI they diverge (environmental tax).

**What we ask of you** (about 2 to 3 hours):
- review the nine rule sheets (one page each, with quotations);
- tell us, to your knowledge:
  - which text employers apply when the statute, the note and the schedule disagree, and which prevails in an audit;
  - whether an instruction explains the schedule's 75 000 F cap;
  - what base is used for the Crédit Foncier (the text refers to the "proportional tax"), and whether rounding down to
    the thousand is applied;
  - whether TDL is computed on basic or gross salary;
  - whether 4.2 % / 750 000 F is still the CNPS rate in force.

You will be credited in the project if you wish. Terms: [to be agreed]. This is not tax advice; the aim is to make
these rules checkable by anyone.
