# Documentação da API — WeBlue

- [`swagger.json`](./swagger.json): especificação OpenAPI 3.0.3 das rotas de produtos, pedidos (RF-006), cupons (RF-007) e vales-presente (RF-008), com exemplos de requisição e resposta. Abra em https://editor.swagger.io para visualizar.
- [`openapi.json`](./openapi.json): especificação gerada automaticamente pelo FastAPI (todas as rotas).
- Documentação interativa da aplicação publicada: https://weblue-rho.vercel.app/docs

Rotas protegidas usam `Authorization: Bearer <access_token>`. Exemplos com `curl` estão no [README principal](../../README.md#exemplos-com-curl-rf-006-rf-007-e-rf-008).
