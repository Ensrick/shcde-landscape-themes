using System;
using System.IO;
using System.Security.Cryptography;
using SHCDESE.API;

namespace LandscapeAnimals
{
    // Exact same binary/version guard as0.2.0, isolated for controlled-boundary
    // lifecycle tests. No configuration, environment or runtime bypass exists.
    internal static class AnimalDependencies
    {
        internal static bool IsReviewedBinary()
        {
            var se = typeof(GameUnitManagerAPI).Assembly;
            using (var stream = File.OpenRead(se.Location))
            using (var hash = SHA256.Create())
            {
                string digest = BitConverter.ToString(hash.ComputeHash(stream)).Replace("-", "").ToLowerInvariant();
                return se.GetName().Version == new Version("2.14.1.0") &&
                    digest == "b170f163e69f7e8f64bda5874d282f4eb5ae5d9d1852e985ed6bef194c80d780";
            }
        }
    }
}
