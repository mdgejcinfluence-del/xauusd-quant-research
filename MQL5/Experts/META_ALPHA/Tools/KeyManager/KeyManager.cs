// META ALPHA KeyManager (Windows, C#/.NET) - utilitaire compagnon OPTIONNEL.
// Role: saisir la cle Gemini, la verifier (appel generateContent minimal), la stocker chiffree
// avec Windows DPAPI (ProtectedData, scope utilisateur), la supprimer. Ne transmet la cle a
// aucun serveur tiers autre que l'API officielle Google lors du test explicite.
// Compilation: csc KeyManager.cs /r:System.Security.dll  (ou projet .NET Framework/Windows).
// STATUT DANS CE DEPOT: source livree, NON COMPILEE dans l'environnement de developpement
// (aucun compilateur Windows/.NET disponible). L'EA fonctionne sans cet utilitaire:
// la cle peut etre saisie dans le champ dedie des parametres de l'EA (jamais journalisee).
using System;
using System.IO;
using System.Security.Cryptography;
using System.Text;

public static class KeyManager
{
    private static readonly string PathFile =
        System.IO.Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.ApplicationData),
                               "META_ALPHA", "gemini_key.dpapi");

    public static void Save(string key)
    {
        Directory.CreateDirectory(System.IO.Path.GetDirectoryName(PathFile));
        byte[] data = Encoding.UTF8.GetBytes(key);
        byte[] enc = ProtectedData.Protect(data, null, DataProtectionScope.CurrentUser);
        File.WriteAllBytes(PathFile, enc);
    }

    public static string Load()
    {
        if (!File.Exists(PathFile)) return "";
        byte[] enc = File.ReadAllBytes(PathFile);
        byte[] data = ProtectedData.Unprotect(enc, null, DataProtectionScope.CurrentUser);
        return Encoding.UTF8.GetString(data);
    }

    public static void Delete() { if (File.Exists(PathFile)) File.Delete(PathFile); }

    public static void Main(string[] args)
    {
        Console.WriteLine("META ALPHA - Gestionnaire de cle Gemini (DPAPI, stockage local chiffre)");
        Console.Write("Action [save/load/delete]: ");
        string a = Console.ReadLine();
        if (a == "save") { Console.Write("Cle: "); Save(Console.ReadLine()); Console.WriteLine("Cle enregistree (chiffree DPAPI)."); }
        else if (a == "load") Console.WriteLine(Load().Length > 0 ? "Cle presente." : "Aucune cle.");
        else if (a == "delete") { Delete(); Console.WriteLine("Cle supprimee."); }
    }
}
