# Gmail search queries

Append the period bounds to every query: `after:YYYY/MM/DD before:YYYY/MM/DD`.
`before:` is exclusive, so to include today use tomorrow's date.
Gmail search is case-insensitive. Run each query separately, page through every result (`pageSize` 50), and merge by thread id.

## How to search without drowning

Broad phrase queries ("unfortunately", "regret to inform") match bank statements, newsletters and job alerts as well as rejections: in a real inbox one of them returned about 10,000 threads. So search in this order and stop widening once the new queries return only noise.

1. **Hiring-platform senders.** These find most events with almost no noise.
2. **Company career senders** the platform queries surfaced or that the user named.
3. **Phrase queries**, always with the noise exclusions below.

Search results may come back without dates or snippets. Do not open every thread in full: call `get_thread` with `messageFormat: MINIMAL`, which returns the date, subject and snippet in one small result, and open the plain-text body only when the snippet does not settle the class (see classification.md). Run independent `get_thread` calls in parallel.

## Noise exclusions

Add to every phrase query (steps 3 and 4):

```
-from:(jobalerts-noreply@linkedin.com OR jobs-listings@linkedin.com OR jobs-noreply@linkedin.com OR newsletters-noreply@linkedin.com OR glassdoor.com OR jobalert.indeed.com OR jobgether.com OR substack.com OR medium.com OR beehiiv.com) -category:promotions
```

If results are still dominated by one sender that is clearly not an employer (a bank, a shop, a newsletter), add it to the exclusions for the rest of the scan.

## 1. Hiring-platform senders

- `from:(greenhouse-mail.io OR greenhouse.io OR lever.co OR hire.lever.co OR myworkday.com OR myworkdayjobs.com OR ashbyhq.com OR smartrecruiters.com OR icims.com)`
- `from:(recruitee.com OR workablemail.com OR workable.com OR jobvite.com OR teamtailor.com OR bamboohr.com OR rippling.com OR personio.com OR breezy.hr OR jazzhr.com OR successfactors.com OR taleo.net OR oraclecloud.com)`
- `from:(gupy.io OR gupy.com.br OR inhire.app OR kenoby.com OR solides.com.br OR recrutei.com.br OR vagas.com.br OR pandape.com.br OR abler.com.br)`
- `from:(amazon.jobs OR careers.microsoft.com OR metacareers.com OR careers.google.com)`

Gupy also sends marketing and talent-pool mail from the same domain; classify by content.

## 2. LinkedIn Easy Apply

- `from:linkedin.com subject:("your application was sent" OR "application was viewed" OR "sua candidatura foi enviada" OR "candidatura foi visualizada" OR "tu solicitud se ha enviado")`

Count "was sent" as `applied` only when no ATS confirmation exists for that company. If this query returns nothing, say in the reply that LinkedIn Easy Apply applications may be missing (LinkedIn's emails can be turned off).

## 3. Phrase queries: rejections

English:

- `"unfortunately" (application OR candidacy OR position OR role)`
- `"move forward with other candidates" OR "moving forward with other candidates" OR "decided not to move forward" OR "not moving forward" OR "will not be moving forward"`
- `"other candidates whose" OR "more closely match" OR "more closely aligned" OR "align more closely"`
- `"not been selected" OR "were not selected" OR "not selected for"`
- `"regret to inform" OR "pursue other candidates" OR "pursuing other candidates"`
- `"position has been filled" OR "role has been filled" OR "filled this role" OR "decided to close the role"`
- `"after careful consideration" (application OR interview OR assessment)`
- `"keep your resume on file" OR "keep your information on file"`

Portuguese:

- `"infelizmente" (candidatura OR vaga OR "processo seletivo")`
- `"seguir com outros candidatos" OR "seguir com outro candidato" OR "outros perfis" OR "não seguir com"`
- `"não foi selecionado" OR "não foi selecionada" OR "não seguiremos" OR "não daremos continuidade"`
- `"feedback do processo seletivo" OR devolutiva OR "retorno sobre o processo"`
- `"processo seletivo" (encerrado OR finalizado OR "não avançou")`

Spanish:

- `"lamentablemente" (candidatura OR postulación OR vacante)`
- `"otros candidatos" OR "no ha sido seleccionado" OR "no ha sido seleccionada"`

## 4. Phrase queries: applications, interviews, offers

- `"thank you for applying" OR "thanks for applying" OR "application received" OR "we have received your application" OR "we've got your application"`
- `"recebemos sua candidatura" OR "candidatura recebida" OR "candidatura confirmada" OR "obrigado por se candidatar" OR "agradecemos pela sua candidatura"`
- `"hemos recibido tu postulación" OR "gracias por postularte"`
- `(interview OR entrevista) (schedule OR invitation OR availability OR agendar OR convite OR "próxima etapa")`
- `(assessment OR "online assessment" OR "coding challenge" OR "teste técnico" OR "desafio técnico" OR avaliação) (invite OR complete OR concluir OR convite)`
- `"offer letter" OR "pleased to offer" OR "proposta de emprego" OR "carta oferta" OR "oferta de empleo"`
