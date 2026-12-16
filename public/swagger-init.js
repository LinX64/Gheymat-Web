window.addEventListener('load', function () {
  window.ui = SwaggerUIBundle({
    url: '/openapi.json',
    dom_id: '#swagger-ui',
    deepLinking: false,
    persistAuthorization: false,
    tryItOutEnabled: true,
    supportedSubmitMethods: ['get'],
    docExpansion: 'list',
    defaultModelsExpandDepth: -1,
    validatorUrl: null
  });
});
