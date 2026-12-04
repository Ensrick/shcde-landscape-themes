using System;
using System.IO;
using System.Security.Cryptography;
using SHCDESE.API;

namespace LandscapeAnimals
{
    // Exact-binary guard. The plugin hooks the Script Extender's private editor
    // placement wrapper and reads GameUnit/GameProjectile fields through compiled
    // offsets, so it runs only on Script Extender builds whose source was reviewed
    // for those members. Each entry is an official release DLL: its assembly
    // version and SHA-256. The review is recorded in ../SE_REVIEW.md. There is no
    // configuration, environment or runtime bypass; an unlisted build keeps the
    // native animals and logs ANIMALS_REFUSED.
    internal static class AnimalDependencies
    {
        // Parallel arrays: index i pairs a version with its official DLL hash.
        private static readonly string[] ReviewedVersions = { "2.14.1.0", "2.14.4.0", "2.14.6.0", "2.15.0.0", "2.15.2.0" };
        private static readonly string[] ReviewedSha256 =
        {
            "b170f163e69f7e8f64bda5874d282f4eb5ae5d9d1852e985ed6bef194c80d780",
            "e1b73d1e64e809ec51b9f2540f8f5dbf5357b5970492c688e9a8a7a8283e7d37",
            "904f735abae1843d2faa2c0229f060c129f0c4c455db0eb5e9503019daa3f61d",
            "e4e4694d948eee7b6704cf9ed7a45c52239d03b63fdde5924e4a111279c5f132",
            "56c2c172284dc8401298cb4bee81cb7969c6970183cbb0d751b9ca5749bab5b6",
        };

        internal static bool IsReviewedBinary()
        {
            var se = typeof(GameUnitManagerAPI).Assembly;
            string digest;
            using (var stream = File.OpenRead(se.Location))
            using (var hash = SHA256.Create())
                digest = BitConverter.ToString(hash.ComputeHash(stream)).Replace("-", "").ToLowerInvariant();
            Version version = se.GetName().Version;
            for (int i = 0; i < ReviewedVersions.Length; i++)
                if (version == new Version(ReviewedVersions[i]) && digest == ReviewedSha256[i]) return true;
            return false;
        }
    }
}
