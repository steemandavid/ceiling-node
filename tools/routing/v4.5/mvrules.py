def A(refs,*an): [auto(q,'F',an if an else None) for q in refs.split()]
A('U6','J4','B6'); A('R11 R12'); A('D3','J4','A4')
A('U12','U16','5'); A('C36 C87','U12','1'); A('R17','U12','4')
for q in [x for x in mvs if x not in done]: A(q)
