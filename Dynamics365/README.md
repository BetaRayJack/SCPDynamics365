# Dynamics 365

Proyecto de extensiones para Microsoft Dataverse y Dynamics 365. Esta carpeta contiene los plugins C#, los recursos web, las soluciones y los controles PCF.

## Empaquetado PCF

El PCF de prueba empaquetable está en [PCF/TestPcfPack](PCF/TestPcfPack).

Desde la raíz del repositorio, cambia primero a esta carpeta:

```powershell
cd .\Dynamics365
```

Para generar el paquete:

1. Ejecuta `npm install` dentro de [PCF/TestPcfPack](PCF/TestPcfPack).
2. Ejecuta `npm run build` dentro de [PCF/TestPcfPack](PCF/TestPcfPack).
3. Desde la raíz de `Dynamics365`, empaqueta la solución:

   ```powershell
   pac solution pack --zipfile .\artifacts\TestPcfSolution.zip --folder .\Solution\TestPcfSolution\src
   ```

Para subirlo a un entorno de pruebas:

1. Inicia sesión en Power Platform con `pac auth create --url https://<tu-entorno>.crm.dynamics.com`.
2. Desde la raíz de `Dynamics365`, importa el zip con `pac solution import --path .\artifacts\TestPcfSolution.zip`.
3. Si el entorno no refresca el componente, publica las personalizaciones con `pac solution publish`.

## Proyectos

- [ScpPlugins](./ScpPlugins): ensamblado .NET para plugins.
- [WebResources](./WebResources): recursos JavaScript.
- [PCF/TestPcfPack](./PCF/TestPcfPack): PCF de prueba listo para empaquetado.
- [Solution/TestPcfSolution](./Solution/TestPcfSolution): solución de prueba de Power Platform.
- [artifacts](./artifacts): paquetes generados.
