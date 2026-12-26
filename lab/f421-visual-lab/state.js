(function(root,factory){const v=factory();if(typeof module==="object")module.exports=v;else root.Morphe=v;})(globalThis,()=>{
const cases={
 puppet:{brand:"HILO",sub:"Teatro de movimiento",title:"El gesto antes de la palabra.",intro:"Tres ejercicios de expresión para una marioneta de hilo. Elige una posición y prepara tu secuencia de ensayo.",label:"Ejercicios de ensayo",photo:"Marioneta de madera con vestido granate y cuerdas de control",options:[
 ["Reposo","Centro y equilibrio","La figura permanece en una posición neutra antes de comenzar el gesto."],
 ["Saludo","Una intención hacia el público","El brazo sube y la mirada acompaña. Observa la continuidad del gesto."],
 ["Reverencia","Cierre y transición","La figura inclina el torso para cerrar la secuencia y volver a la posición neutra."]],reset:"Volver a reposo",save:"Añadir al ensayo",saved:"Ejercicio añadido",unit:"Movimiento",note:"La fotografía muestra una figura de referencia; no reproduce el movimiento seleccionado."},
 pottery:{brand:"ESTRATO",sub:"Mesa de estudio cerámico",title:"Leer el fragmento.",intro:"Examina la forma conservada y registra una hipótesis sobre la parte de la vasija.",label:"Parte conservada",photo:"Vasija de terracota fragmentada, perfil y fragmentos sobre superficie de conservación",options:[
 ["Borde","Abertura y perfil","El borde aporta indicios sobre la abertura y el perfil original del recipiente."],
 ["Cuerpo","Superficie y curvatura","Los fragmentos del cuerpo conservan rasgos de la pared y su decoración."],
 ["Base","Apoyo y forma","La base aporta información sobre cómo se apoyaba la vasija."]],reset:"Restablecer clasificación",save:"Registrar hipótesis",saved:"Hipótesis registrada",unit:"Clasificación",note:"FC-014 · Pieza ficticia de estudio. La imagen no certifica la identificación."},
 sundial:{brand:"MERIDIANO",sub:"Gabinete de instrumentos solares",title:"La hora de la sombra.",intro:"Explora cómo cambia la posición de una sombra a lo largo del día. Elige un momento solar para comparar el esquema.",label:"Momento del día",photo:"Reloj solar de latón con gnomon triangular sobre piedra caliza",options:[
 ["09:00","Mañana","La sombra ocupa un extremo del recorrido representado."],
 ["12:00","Mediodía solar","En este esquema idealizado, la sombra señala el eje central."],
 ["15:00","Tarde","La sombra se desplaza hacia el extremo opuesto del recorrido."]],reset:"Volver a la mañana",save:"Guardar comparación",saved:"Comparación guardada",unit:"Hora solar",note:"Esquema ilustrativo, sin cálculo de latitud, fecha ni hora civil."}
};
function initial(key){if(!Object.hasOwn(cases,key))throw Error("sector");return {key,choice:0,saved:null};}
function reduce(s,action){if(action.type==="select"&&Number.isInteger(action.index)&&action.index>=0&&action.index<3)return {...s,choice:action.index,saved:null};if(action.type==="save")return {...s,saved:s.choice};if(action.type==="reset")return initial(s.key);return s;}
return {cases,initial,reduce};
});
