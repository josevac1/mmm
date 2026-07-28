# Guía de evidencias — Reto 3 CI/CD

## Objetivo

Demostrar que el trabajo `deploy` solo se ejecuta cuando el trabajo
`build-test` termina correctamente.

La corrección importante del workflow es:

```yaml
deploy:
  needs: build-test
  if: ${{ needs.build-test.result == 'success' }}
```

`needs` crea la dependencia entre los trabajos. Si `build-test` falla,
GitHub Actions omite `deploy`.

## 1. Preparación

El workflow activo está en `.github/workflows/ci-cd.yml`.

El despliegue publica la imagen en GitHub Container Registry (`ghcr.io`) con
el `GITHUB_TOKEN`, que GitHub crea automáticamente. No se debe crear un
secreto para ese token.

Sí se necesita un clúster Kubernetes al que el runner de GitHub pueda acceder.
Guarde su kubeconfig como un secreto del repositorio:

1. En PowerShell, copie el kubeconfig codificado en Base64:

   ```powershell
   [Convert]::ToBase64String(
     [IO.File]::ReadAllBytes("$HOME\.kube\config")
   ) | Set-Clipboard
   ```

2. En GitHub abra `Settings > Secrets and variables > Actions`.
3. Seleccione `New repository secret`.
4. Use el nombre `KUBE_CONFIG_B64` y pegue el valor.

Importante: un clúster local de Minikube o Docker Desktop normalmente no es
accesible desde `ubuntu-latest`. Para este workflow se necesita un clúster con
un endpoint alcanzable desde Internet y autorizado mediante el kubeconfig.

Después de la primera publicación, compruebe que el paquete de contenedor
pueda ser descargado por el clúster. Para una práctica puede cambiar su
visibilidad a pública en `GitHub > perfil u organización > Packages >
app-ejemplo-evaluacion > Package settings > Change visibility`.

## 2. Publicar el proyecto

Esta carpeta todavía no es un repositorio Git. Cree primero un repositorio
vacío en GitHub llamado `app-ejemplo-evaluacion`, sin README ni `.gitignore`.
Luego ejecute, sustituyendo `TU_USUARIO`:

```powershell
git init
git branch -M main
git add .
git commit -m "Configurar aplicacion y pipeline CI/CD"
git remote add origin https://github.com/TU_USUARIO/app-ejemplo-evaluacion.git
git push -u origin main
```

Cada `push` a `main` iniciará el workflow. También puede ejecutarlo desde
`Actions > ci-cd > Run workflow`.

## 3. Secuencia para obtener las seis evidencias

### Evidencia 1 — Pipeline inicial

Para reproducir el defecto inicial, quite temporalmente estas dos líneas del
trabajo `deploy`:

```yaml
needs: build-test
if: ${{ needs.build-test.result == 'success' }}
```

Confirme y publique el cambio:

```powershell
git add .github/workflows/ci-cd.yml
git commit -m "Agregar pipeline inicial sin dependencia"
git push
```

Capture la página `Actions > ci-cd > ejecución`, mostrando el diagrama con
`Construccion y pruebas` y `Construccion de imagen y despliegue`.

### Evidencia 2 — Prueba fallida intencionalmente

En `test/server.test.js`, cambie temporalmente:

```js
assert.strictEqual(response.status, 200);
```

por:

```js
assert.strictEqual(response.status, 500);
```

Luego publique:

```powershell
git add test/server.test.js
git commit -m "Provocar falla intencional para demostrar el defecto"
git push
```

Abra el job `Construccion y pruebas`, despliegue el paso `Ejecutar pruebas` y
capture el error donde se comparan `200` y `500`.

### Evidencia 3 — Comportamiento defectuoso

En la misma ejecución de la evidencia 2, capture el diagrama completo. Debe
verse que `Construccion y pruebas` falló, pero que el job de despliegue no fue
omitido: comenzó a ejecutarse porque ambos trabajos eran independientes.

No importa si el despliegue termina verde o rojo por otra causa; la evidencia
del defecto es que se ejecutó a pesar del fallo de pruebas.

### Evidencia 4 — Workflow corregido

Sin reparar todavía la prueba intencional, restaure en `deploy`:

```yaml
needs: build-test
if: ${{ needs.build-test.result == 'success' }}
```

Publique el cambio:

```powershell
git add .github/workflows/ci-cd.yml
git commit -m "Condicionar despliegue al resultado de las pruebas"
git push
```

Capture el archivo `.github/workflows/ci-cd.yml` en GitHub mostrando el bloque
`deploy`, especialmente `needs: build-test`.

### Evidencia 5 — Pruebas fallidas y despliegue omitido

Abra la ejecución causada por la evidencia 4 y capture su diagrama. Debe verse:

- `Construccion y pruebas`: rojo, porque la prueba sigue esperando `500`.
- `Construccion de imagen y despliegue`: gris y marcado como `Skipped`.
- Una línea de dependencia entre ambos trabajos.

### Evidencia 6 — Ejecución final exitosa

Restaure en `test/server.test.js`:

```js
assert.strictEqual(response.status, 200);
```

Publique la reparación:

```powershell
git add test/server.test.js
git commit -m "Restaurar prueba y completar pipeline exitoso"
git push
```

Capture el diagrama final con los dos jobs verdes. Como evidencia adicional,
abra el último paso de despliegue y muestre el mensaje de rollout exitoso.

## 4. Qué debe verse en cada captura

Procure que cada captura incluya:

- Nombre del workflow: `ci-cd`.
- Mensaje o SHA del commit.
- Nombre de los jobs.
- Estado verde, rojo o `Skipped`, según la evidencia.
- En capturas de código, la ruta `.github/workflows/ci-cd.yml`.

No capture el contenido de `KUBE_CONFIG_B64`, tokens ni otras credenciales.
