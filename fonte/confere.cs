using System;using System.Linq;using Mono.Cecil;
class C{static void Main(string[] a){var r=new DefaultAssemblyResolver();foreach(var d in r.GetSearchDirectories())r.RemoveSearchDirectory(d);r.AddSearchDirectory("/usr/lib/mono/4.5-api");
foreach(var f in a){var m=ModuleDefinition.ReadModule(f,new ReaderParameters{AssemblyResolver=r});int n=0,b=0;
foreach(var x in m.GetMemberReferences()){n++;object d=null;try{d=x is MethodReference?(object)((MethodReference)x).Resolve():((FieldReference)x).Resolve();}catch{} if(d==null){b++;Console.WriteLine("  FALTA "+x.FullName);}}
foreach(var t in m.GetTypeReferences()){n++;if(t.Resolve()==null){b++;Console.WriteLine("  FALTA "+t);}}
Console.WriteLine(f+": "+n+" referencias, "+b+" faltando");}}}
